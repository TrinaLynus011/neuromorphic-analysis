import time
import pandas as pd
from uuid import UUID
from datetime import datetime, timezone
from typing import Dict, Any, List, Tuple, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.database.models.clinical import Patient, Admission
from app.database.models.prediction import RiskPrediction, PredictionHistory, PredictionSnapshot
from app.repositories.risk_repo import RiskRepository
from app.ai.pipeline.feature_engineering import ClinicalFeatureExtractor
from app.ai.pipeline.preprocessing import ClinicalPreprocessor
from app.ai.registry.version_manager import PredictionVersionManager
from app.core.logging.logger import logger

class InferenceEngine:
    """Coordinates patient readmission risk inference, classification scoring, and caching."""

    # Simple in-memory cache mapping (patient_id, model_id) -> (risk_score, classification, timestamp)
    _prediction_cache: Dict[Tuple[UUID, UUID], Tuple[float, str, datetime]] = {}
    CACHE_EXPIRATION_SECONDS = 300 # 5 minutes

    def __init__(self, session: AsyncSession):
        self.session = session
        self.risk_repo = RiskRepository(session)
        self.version_manager = PredictionVersionManager(session)

    @classmethod
    def get_cached_prediction(cls, patient_id: UUID, model_id: UUID) -> Optional[Tuple[float, str]]:
        """Returns cached prediction if it is still valid within cache window."""
        key = (patient_id, model_id)
        if key in cls._prediction_cache:
            score, classification, timestamp = cls._prediction_cache[key]
            elapsed = (datetime.now(timezone.utc) - timestamp).total_seconds()
            if elapsed < cls.CACHE_EXPIRATION_SECONDS:
                logger.debug("Prediction cache HIT", patient_id=str(patient_id), model_id=str(model_id))
                return score, classification
        return None

    @classmethod
    def write_cached_prediction(cls, patient_id: UUID, model_id: UUID, score: float, classification: str) -> None:
        """Stores prediction results in the cache."""
        cls._prediction_cache[(patient_id, model_id)] = (score, classification, datetime.now(timezone.utc))

    def classify_risk(self, risk_score: float) -> str:
        """Classifies risk score into priority categories."""
        if risk_score < 0.2:
            return "LOW"
        elif risk_score < 0.5:
            return "MEDIUM"
        elif risk_score < 0.8:
            return "HIGH"
        else:
            return "CRITICAL"

    async def predict_patient_risk(self, patient_id: UUID, model_id: Optional[UUID] = None) -> Dict[str, Any]:
        """
        Calculates and logs readmission risk score for a single patient.
        If no model_id is provided, the active model is used.
        """
        start_time = time.time()

        # 1. Load Model wrapper
        if model_id:
            model_meta, model_wrapper = await self.version_manager.load_model_wrapper_by_id(model_id)
        else:
            model_meta, model_wrapper = await self.version_manager.load_active_model_wrapper()

        # 2. Check Cache
        cached = self.get_cached_prediction(patient_id, model_meta.id)
        if cached:
            score, classification = cached
            return {
                "patient_id": str(patient_id),
                "model_id": str(model_meta.id),
                "model_name": model_meta.name,
                "model_version": model_meta.version,
                "risk_score": score,
                "classification": classification,
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "cache_hit": True,
                "inference_latency_seconds": 0.0
            }

        # 3. Fetch Patient with all related clinical entities preloaded
        query = (
            select(Patient)
            .filter(Patient.id == patient_id)
            .options(
                selectinload(Patient.admissions).selectinload(Admission.discharge),
                selectinload(Patient.heart_rates),
                selectinload(Patient.blood_pressures),
                selectinload(Patient.respirations),
                selectinload(Patient.temperatures),
                selectinload(Patient.oxygen_saturations),
                selectinload(Patient.glucoses),
                selectinload(Patient.bmis),
                selectinload(Patient.medication_orders),
                selectinload(Patient.activity_logs),
                selectinload(Patient.sleep_logs),
                selectinload(Patient.events),
                selectinload(Patient.predictions)
            )
        )
        result = await self.session.execute(query)
        patient = result.scalars().first()
        if not patient:
            raise ValueError(f"Patient with ID {patient_id} not found in clinical database.")

        # 4. Extract Features
        extractor = ClinicalFeatureExtractor()
        features_dict = extractor.extract_features_from_patient(patient)
        X_df = pd.DataFrame([features_dict])

        # 5. Preprocess Features
        preprocessor = ClinicalPreprocessor()
        X_imputed = preprocessor.impute_missing(X_df)
        X_clipped = preprocessor.handle_outliers(X_imputed)
        X_final = preprocessor.fit_transform(X_clipped)

        # Convert to feature vector and run inference
        X_vec = X_final.values
        probs = model_wrapper.predict_proba(X_vec)
        risk_score = float(probs[0])
        classification = self.classify_risk(risk_score)

        # 6. Save results to DB
        now = datetime.now(timezone.utc)
        
        # Save RiskPrediction
        pred_record = RiskPrediction(
            patient_id=patient_id,
            model_id=model_meta.id,
            risk_score=risk_score,
            classification=classification,
            generated_at=now
        )
        self.session.add(pred_record)
        await self.session.flush()

        # Save PredictionSnapshot (features snapshot)
        snapshot = PredictionSnapshot(
            prediction_id=pred_record.id,
            feature_state=features_dict
        )
        self.session.add(snapshot)

        # Save PredictionHistory (audit logs)
        history = PredictionHistory(
            prediction_id=pred_record.id,
            risk_score=risk_score,
            generated_at=now
        )
        self.session.add(history)
        await self.session.flush()

        # 7. Update Cache
        self.write_cached_prediction(patient_id, model_meta.id, risk_score, classification)

        elapsed = time.time() - start_time
        logger.info(
            "Patient risk inference executed and recorded",
            patient_id=str(patient_id),
            model_id=str(model_meta.id),
            score=risk_score,
            latency=elapsed
        )

        return {
            "patient_id": str(patient_id),
            "model_id": str(model_meta.id),
            "model_name": model_meta.name,
            "model_version": model_meta.version,
            "risk_score": risk_score,
            "classification": classification,
            "generated_at": now.isoformat(),
            "cache_hit": False,
            "inference_latency_seconds": elapsed
        }

    async def predict_batch_risk(self, patient_ids: List[UUID], model_id: Optional[UUID] = None) -> List[Dict[str, Any]]:
        """Processes readmission risk predictions for a list of patients."""
        results = []
        for pid in patient_ids:
            try:
                res = await self.predict_patient_risk(pid, model_id)
                results.append(res)
            except Exception as e:
                logger.error("Failed batch prediction for patient", patient_id=str(pid), error=str(e))
                results.append({
                    "patient_id": str(pid),
                    "status": "failed",
                    "error": str(e)
                })
        return results
