from typing import Dict, Any, List, Optional
from uuid import UUID
from datetime import datetime, timezone, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.database.models.clinical import Patient
from app.ai.pipeline.inference import InferenceEngine
from app.ai.pipeline.training import TrainingEngine
from app.ai.registry.version_manager import PredictionVersionManager
from app.core.logging.logger import logger

class ClinicalIntelligenceService:
    """Clinical Intelligence Service coordinating clinical predictors, training runs, and trajectory analysis."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
        self.inference_engine = InferenceEngine(session)
        self.training_engine = TrainingEngine(session)
        self.version_manager = PredictionVersionManager(session)

    async def predict_readmission(self, patient_id: UUID, model_version: Optional[str] = None) -> Dict[str, Any]:
        """Runs the readmission prediction inference pipeline for a patient."""
        model_id = None
        if model_version:
            # Resolve version string to model_id
            meta = await self.version_manager.get_model_by_version("readmission_model", model_version)
            if meta:
                model_id = meta.id

        return await self.inference_engine.predict_patient_risk(patient_id, model_id)

    async def estimate_risk(self, patient_id: UUID, parameters: Optional[dict] = None) -> Dict[str, Any]:
        """Estimates multi-dimensional deterioration risk for a patient."""
        pred = await self.inference_engine.predict_patient_risk(patient_id)
        return {
            "patient_id": str(patient_id),
            "risk_score": pred["risk_score"],
            "classification": pred["classification"],
            "factors": ["vitals_variability", "demographics_coefficient"]
        }

    async def forecast_trajectory(self, patient_id: UUID, forecast_hours: int = 72) -> List[Dict[str, Any]]:
        """Forecasts patient physiological risk trajectory over future intervals."""
        # Query current risk
        pred = await self.inference_engine.predict_patient_risk(patient_id)
        current_score = pred["risk_score"]
        
        now = datetime.now(timezone.utc)
        
        # Simulate trajectory based on recent event frequency trend
        # If there are active alerts or events in the last 24 hours, risk tends to drift up
        query = select(Patient).filter(Patient.id == patient_id).options(selectinload(Patient.events))
        res = await self.session.execute(query)
        patient = res.scalars().first()
        
        event_count = len(patient.events) if patient and patient.events else 0
        drift = 0.02 * event_count if event_count > 0 else -0.01 # drift down if stable
        
        trajectory = []
        for i in range(1, (forecast_hours // 24) + 1):
            future_time = now + timedelta(days=i)
            # Clip between 0.0 and 1.0
            predicted_future_score = max(0.01, min(0.99, current_score + (drift * i)))
            trajectory.append({
                "timestamp": future_time.isoformat(),
                "risk_score": float(predicted_future_score),
                "classification": self.inference_engine.classify_risk(predicted_future_score)
            })
        return trajectory

    async def detect_deterioration(self, patient_id: UUID) -> Dict[str, Any]:
        """Monitors patient physiological readings for acute deterioration (sepsis, organ failures)."""
        query = select(Patient).filter(Patient.id == patient_id).options(
            selectinload(Patient.heart_rates),
            selectinload(Patient.oxygen_saturations),
            selectinload(Patient.respirations),
            selectinload(Patient.temperatures)
        )
        res = await self.session.execute(query)
        p = res.scalars().first()
        if not p:
            raise ValueError("Patient not found")

        # Clinical rule-based deterioration check (SIRS / qSOFA simplified criteria)
        hr = p.heart_rates[-1].value if p.heart_rates else 75
        o2 = p.oxygen_saturations[-1].value if p.oxygen_saturations else 98.0
        resp = p.respirations[-1].value if p.respirations else 16
        temp = p.temperatures[-1].value if p.temperatures else 37.0

        deterioration_points = 0
        reasons = []

        if hr > 100:
            deterioration_points += 1
            reasons.append("Tachycardia (HR > 100)")
        if o2 < 92.0:
            deterioration_points += 2
            reasons.append("Hypoxia (SpO2 < 92%)")
        if resp > 22:
            deterioration_points += 1
            reasons.append("Tachypnea (Resp > 22)")
        if temp > 38.3 or temp < 36.0:
            deterioration_points += 1
            reasons.append(f"Abnormal Temperature ({temp}°C)")

        deterioration_prob = float(min(0.95, 0.05 + 0.25 * deterioration_points))
        alert_triggered = deterioration_points >= 2

        return {
            "patient_id": str(patient_id),
            "deterioration_probability": deterioration_prob,
            "alert_triggered": alert_triggered,
            "reasons": reasons,
            "monitored_vitals": {
                "heart_rate": hr,
                "oxygen_saturation": o2,
                "respiration": resp,
                "temperature": temp
            }
        }

    async def plan_intervention(self, patient_id: UUID, risk_score: float) -> List[Dict[str, Any]]:
        """Formulates and prioritizes clinical care intervention plans."""
        interventions = []
        if risk_score >= 0.8:
            interventions.append({
                "intervention": "Immediate clinical team alert and ICU review",
                "priority": "CRITICAL",
                "category": "Immediate Response"
            })
        if risk_score >= 0.5:
            interventions.append({
                "intervention": "Schedule follow-up cardiology or specialty clinic in 24 hours",
                "priority": "HIGH",
                "category": "Clinical Follow-up"
            })
            interventions.append({
                "intervention": "Review recent medication adherence and check prescription refills",
                "priority": "HIGH",
                "category": "Medication Review"
            })
        else:
            interventions.append({
                "intervention": "Routine wellness check via telemedicine portal in 7 days",
                "priority": "LOW",
                "category": "Routine Follow-up"
            })
            interventions.append({
                "intervention": "Encourage patient wearable tracking logging",
                "priority": "LOW",
                "category": "Patient Self-Care"
            })
        return interventions
