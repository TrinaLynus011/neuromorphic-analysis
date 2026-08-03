from datetime import datetime, timezone
from typing import Dict, Any, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.database.models.clinical import Patient, Admission
from app.ai.pipeline.inference import InferenceEngine
from app.ai.pipeline.feature_engineering import ClinicalFeatureExtractor
from app.ai.pipeline.preprocessing import ClinicalPreprocessor, DEFAULT_PHYSIOLOGICAL_BASELINE
from app.core.logging.logger import logger

class InterventionSimulator:
    """Simulates hypothetical clinical state improvements to estimate potential readmission risk reduction."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.inference_engine = InferenceEngine(session)

    async def simulate_intervention(
        self, patient_id: UUID, simulated_improvements: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Extracts patient's current clinical features, overlays simulated improvements,
        runs the active ML model, and compares original vs. simulated risk metrics.
        """
        # 1. Fetch Patient with preloaded relations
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
            raise ValueError(f"Patient with ID {patient_id} not found.")

        # 2. Extract original features and get baseline risk
        extractor = ClinicalFeatureExtractor()
        orig_features = extractor.extract_features_from_patient(patient)
        
        # Load active model wrapper
        model_meta, model_wrapper = await self.inference_engine.version_manager.load_active_model_wrapper()
        
        # Original inference
        import pandas as pd
        X_orig_df = pd.DataFrame([orig_features])
        preprocessor = ClinicalPreprocessor()
        X_orig_imputed = preprocessor.impute_missing(X_orig_df)
        X_orig_clipped = preprocessor.handle_outliers(X_orig_imputed)
        X_orig_final = preprocessor.fit_transform(X_orig_clipped)
        probs_orig = model_wrapper.predict_proba(X_orig_final.values)
        original_score = float(probs_orig[0])

        # 3. Apply simulated improvements to feature dictionary
        sim_features = orig_features.copy()
        
        # Simulated scenario: Medication Adherence Improved
        if simulated_improvements.get("medication_adherence_improved", False) or simulated_improvements.get("medication_adherence", 0.0) >= 0.8:
            sim_features["previous_risk_score"] = max(0.1, sim_features.get("previous_risk_score", 0.5) - 0.15)

        # Simulated scenario: Vitals Stabilized
        if simulated_improvements.get("vitals_stabilized", False) or "heart_rate" in simulated_improvements or "blood_pressure_systolic" in simulated_improvements:
            sim_features["heart_rate"] = float(simulated_improvements.get("heart_rate", 72.0))
            sim_features["heart_rate_mean"] = float(simulated_improvements.get("heart_rate", 72.0))
            sim_features["heart_rate_std"] = 1.5
            sim_features["blood_pressure_systolic"] = float(simulated_improvements.get("blood_pressure_systolic", 120.0))
            sim_features["blood_pressure_systolic_mean"] = float(simulated_improvements.get("blood_pressure_systolic", 120.0))
            sim_features["blood_pressure_diastolic"] = float(simulated_improvements.get("blood_pressure_diastolic", 80.0))
            sim_features["blood_pressure_diastolic_mean"] = float(simulated_improvements.get("blood_pressure_diastolic", 80.0))
            sim_features["temperature"] = float(simulated_improvements.get("temperature", 36.8))
            sim_features["temperature_mean"] = float(simulated_improvements.get("temperature", 36.8))
            sim_features["oxygen_saturation"] = float(simulated_improvements.get("oxygen_saturation", 98.0))
            sim_features["oxygen_saturation_mean"] = float(simulated_improvements.get("oxygen_saturation", 98.0))
            sim_features["glucose"] = float(simulated_improvements.get("glucose", 100.0))
            sim_features["glucose_mean"] = float(simulated_improvements.get("glucose", 100.0))

        # Simulated scenario: Lifestyle Improved
        if simulated_improvements.get("lifestyle_improved", False) or "sleep_hours" in simulated_improvements or "activity_minutes" in simulated_improvements:
            sim_features["sleep_hours_mean"] = float(simulated_improvements.get("sleep_hours", 8.0))
            sim_features["activity_minutes_mean"] = float(simulated_improvements.get("activity_minutes", 45.0))

        # Simulated scenario: Appointment Completed
        if simulated_improvements.get("appointment_completed", False):
            sim_features["time_since_last_event"] = max(24.0, sim_features.get("time_since_last_event", 12.0))

        # Simulated scenario: Lab Values Normalized
        if simulated_improvements.get("labs_normalized", False) or simulated_improvements.get("lab_values_normalized", False):
            sim_features["event_frequency_24h"] = max(0.0, sim_features.get("event_frequency_24h", 0.0) - 2.0)
            sim_features["event_count"] = max(0.0, sim_features.get("event_count", 0.0) - 2.0)

        # 4. Run model on simulated feature dictionary
        X_sim_df = pd.DataFrame([sim_features])
        X_sim_imputed = preprocessor.impute_missing(X_sim_df)
        X_sim_clipped = preprocessor.handle_outliers(X_sim_imputed)
        X_sim_final = preprocessor.fit_transform(X_sim_clipped)
        probs_sim = model_wrapper.predict_proba(X_sim_final.values)
        simulated_score = float(probs_sim[0])

        risk_reduction = max(0.0, original_score - simulated_score)

        # Compute estimation metadata
        confidence_score = 0.85
        expected_timeline_days = 14
        if "medication_adherence" in simulated_improvements:
            expected_timeline_days = 7
        if "vitals_stabilized" in simulated_improvements:
            expected_timeline_days = 3

        logger.info(
            "Intervention simulation completed",
            patient_id=str(patient_id),
            orig_risk=original_score,
            sim_risk=simulated_score,
            reduction=risk_reduction
        )

        return {
            "patient_id": str(patient_id),
            "original_risk_score": original_score,
            "simulated_risk_score": simulated_score,
            "risk_reduction": risk_reduction,
            "confidence_score": confidence_score,
            "expected_timeline_days": expected_timeline_days
        }
