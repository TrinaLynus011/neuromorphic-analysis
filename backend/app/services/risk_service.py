from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_
import numpy as np

from app.repositories.risk_repo import RiskRepository
from app.repositories.timeline_repo import TimelineRepository
from app.database.models.prediction import RiskPrediction, PredictionHistory, PredictionSnapshot
from app.database.models.events import PatientEvent
from app.core.logging.logger import logger

class RiskService:
    """Risk Service managing prediction trajectory trends, transitions, and timeline analysis."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
        self.risk_repo = RiskRepository(session)
        self.timeline_repo = TimelineRepository(session)

    async def get_patient_trajectory(self, patient_id: UUID, limit: int = 50) -> List[RiskPrediction]:
        """Fetch historical risk predictions."""
        return await self.risk_repo.get_risk_trajectory(patient_id, limit=limit)

    async def log_prediction_run(
        self,
        patient_id: UUID,
        model_id: UUID,
        risk_score: float,
        classification: str,
        features_snapshot: dict
    ) -> RiskPrediction:
        """Saves prediction model outputs along with audit tracking logs and inputs."""
        now = datetime.now(timezone.utc)
        
        # 1. Save core prediction record
        prediction = RiskPrediction(
            patient_id=patient_id,
            model_id=model_id,
            risk_score=risk_score,
            classification=classification,
            generated_at=now
        )
        prediction = await self.risk_repo.save(prediction)
        
        # 2. Save immutable feature input state snapshot
        snapshot = PredictionSnapshot(
            prediction_id=prediction.id,
            feature_state=features_snapshot
        )
        await self.risk_repo.save_snapshot(snapshot)

        # 3. Log history record
        history = PredictionHistory(
            prediction_id=prediction.id,
            risk_score=risk_score,
            generated_at=now
        )
        await self.risk_repo.save_history(history)
        
        logger.info(
            "Readmission prediction logged",
            prediction_id=str(prediction.id),
            patient_id=str(patient_id),
            score=risk_score
        )
        return prediction

    async def compare_predictions(self, first_id: UUID, second_id: UUID) -> Dict[str, Any]:
        """Compares two predictions and their inputs to trace risk changes."""
        pred1 = await self.risk_repo.get_by_id(first_id)
        pred2 = await self.risk_repo.get_by_id(second_id)
        
        if not pred1 or not pred2:
            raise ValueError("One or both prediction records not found")

        snap1 = await self.risk_repo.get_snapshot(first_id)
        snap2 = await self.risk_repo.get_snapshot(second_id)
        
        features1 = snap1.feature_state if snap1 else {}
        features2 = snap2.feature_state if snap2 else {}

        # Track differences in feature states
        feature_diffs = {}
        for k in features1.keys():
            if k in features2 and isinstance(features1[k], (int, float)):
                feature_diffs[k] = float(features2[k] - features1[k])

        return {
            "predictions": {
                "first": {
                    "id": str(pred1.id),
                    "score": pred1.risk_score,
                    "class": pred1.classification,
                    "date": pred1.generated_at.isoformat() if pred1.generated_at else None
                },
                "second": {
                    "id": str(pred2.id),
                    "score": pred2.risk_score,
                    "class": pred2.classification,
                    "date": pred2.generated_at.isoformat() if pred2.generated_at else None
                }
            },
            "feature_differences": feature_diffs,
            "score_diff": float(pred2.risk_score - pred1.risk_score)
        }

    async def get_risk_timeline(self, patient_id: UUID, limit: int = 50) -> Dict[str, Any]:
        """
        Synthesizes a combined chronological timeline of both risk scores and clinical events
        to enable holistic correlation analysis.
        """
        # Fetch predictions
        preds = await self.get_patient_trajectory(patient_id, limit=limit)
        
        # Fetch clinical events
        events = await self.timeline_repo.get_patient_timeline(patient_id, limit=limit)

        timeline_entries = []

        for p in preds:
            timeline_entries.append({
                "type": "RISK_PREDICTION",
                "timestamp": p.generated_at.isoformat() if p.generated_at else p.created_at.isoformat(),
                "score": p.risk_score,
                "classification": p.classification,
                "model_id": str(p.model_id)
            })

        for e in events:
            timeline_entries.append({
                "type": "CLINICAL_EVENT",
                "timestamp": e.created_at.isoformat(),
                "event_id": str(e.id),
                "payload": e.payload
            })

        # Sort combined timeline chronological descending (latest first)
        timeline_entries = sorted(timeline_entries, key=lambda x: x["timestamp"], reverse=True)

        return {
            "patient_id": str(patient_id),
            "timeline": timeline_entries[:limit]
        }

    async def analyze_risk_trend(self, patient_id: UUID) -> Dict[str, Any]:
        """
        Analyzes historical risk predictions to calculate risk progression trend slopes
        and classification transitions.
        """
        preds = await self.get_patient_trajectory(patient_id, limit=10)
        if not preds or len(preds) < 2:
            return {
                "patient_id": str(patient_id),
                "trend": "STABLE",
                "slope": 0.0,
                "transitions": [],
                "message": "Insufficient prediction history to calculate risk trends."
            }

        # Order ascending (oldest first) to calculate slope
        sorted_preds = sorted(preds, key=lambda x: x.generated_at or x.created_at)
        scores = [p.risk_score for p in sorted_preds]
        times = [(p.generated_at or p.created_at).timestamp() for p in sorted_preds]

        # Fit simple linear regression slope
        # normalize times to starting at 0
        t0 = times[0]
        norm_times = [t - t0 for t in times]
        
        # Calculate slope: change in risk per day (86400 seconds)
        if len(set(norm_times)) > 1:
            slope = float(np.polyfit(norm_times, scores, 1)[0]) * 86400.0
        else:
            slope = 0.0

        if slope > 0.05:
            trend = "INCREASING"
        elif slope < -0.05:
            trend = "DECREASING"
        else:
            trend = "STABLE"

        # Transition tracking
        transitions = []
        for i in range(len(sorted_preds) - 1):
            p_old = sorted_preds[i]
            p_new = sorted_preds[i+1]
            if p_old.classification != p_new.classification:
                transitions.append({
                    "from_classification": p_old.classification,
                    "to_classification": p_new.classification,
                    "timestamp": p_new.generated_at.isoformat() if p_new.generated_at else p_new.created_at.isoformat(),
                    "score_delta": float(p_new.risk_score - p_old.risk_score)
                })

        # Confidence interval: standard deviation as metric of predictability variance
        confidence_variance = float(np.std(scores))

        return {
            "patient_id": str(patient_id),
            "trend": trend,
            "slope_change_per_day": slope,
            "confidence_variance": confidence_variance,
            "transitions": transitions,
            "current_risk": sorted_preds[-1].risk_score,
            "current_classification": sorted_preds[-1].classification
        }
