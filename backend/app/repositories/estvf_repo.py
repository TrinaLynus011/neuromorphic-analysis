from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.base import BaseRepository
from app.database.models.estvf import (
    ExplanationRegistry,
    TrustScore,
    ClinicianFeedback,
    ValidationMetric
)

class EstvfRepository(BaseRepository[ExplanationRegistry]):
    """
    Repository for all ESTVF (Explainability Science & Trust Validation Framework) database operations.
    """

    def __init__(self, session: AsyncSession):
        super().__init__(model=ExplanationRegistry, session=session)

    async def get_explanation_by_prediction(self, prediction_id: str) -> Optional[ExplanationRegistry]:
        """Retrieve explanation registered for a specific risk prediction."""
        query = select(self.model).filter(self.model.prediction_id == prediction_id)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_explanation_registry(
        self,
        prediction_id: str,
        explanation_method: str,
        explanation_data: dict,
        version: str = "1.0.0"
    ) -> ExplanationRegistry:
        """Register or update model explanation attributions (e.g. SHAP values)."""
        existing = await self.get_explanation_by_prediction(prediction_id)
        now = datetime.now(timezone.utc)
        if existing:
            existing.explanation_data = explanation_data
            existing.explanation_method = explanation_method
            existing.version = version
            existing.updated_at = now
            await self.session.flush()
            return existing

        explanation = ExplanationRegistry(
            prediction_id=prediction_id,
            explanation_method=explanation_method,
            explanation_data=explanation_data,
            version=version
        )
        self.session.add(explanation)
        await self.session.flush()
        return explanation

    async def save_trust_score(
        self,
        prediction_id: str,
        clinician_trust_score: float,
        patient_trust_score: float,
        model_trust_score: float,
        explanation_trust_score: float,
        recommendation_trust_score: float,
        overall_ai_trust_score: float
    ) -> TrustScore:
        """Log a multidimensional trust score evaluation snapshot."""
        score = TrustScore(
            prediction_id=prediction_id,
            clinician_trust_score=clinician_trust_score,
            patient_trust_score=patient_trust_score,
            model_trust_score=model_trust_score,
            explanation_trust_score=explanation_trust_score,
            recommendation_trust_score=recommendation_trust_score,
            overall_ai_trust_score=overall_ai_trust_score
        )
        self.session.add(score)
        await self.session.flush()
        return score

    async def get_latest_trust_scores(self, limit: int = 10) -> List[TrustScore]:
        """Retrieve recent multidimensional trust score logs."""
        query = select(TrustScore).order_by(TrustScore.created_at.desc()).limit(limit)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_clinician_feedback(
        self,
        explanation_id: UUID,
        clinician_id: str,
        rating: float,
        decision_confidence: float,
        cognitive_load_score: float,
        reading_time_seconds: float,
        feedback_text: Optional[str] = None
    ) -> ClinicianFeedback:
        """Record clinician interpretability ratings and survey feedback logs."""
        feedback = ClinicianFeedback(
            explanation_id=explanation_id,
            clinician_id=clinician_id,
            rating=rating,
            decision_confidence=decision_confidence,
            cognitive_load_score=cognitive_load_score,
            reading_time_seconds=reading_time_seconds,
            feedback_text=feedback_text
        )
        self.session.add(feedback)
        await self.session.flush()
        return feedback

    async def get_feedbacks_by_explanation(self, explanation_id: UUID) -> List[ClinicianFeedback]:
        """Fetch all clinician feedback questionnaires logged under an explanation."""
        query = select(ClinicianFeedback).filter(ClinicianFeedback.explanation_id == explanation_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_validation_metric(
        self,
        explanation_id: UUID,
        completeness: float,
        consistency: float,
        fidelity: float,
        simplicity: float,
        temporal_stability: float
    ) -> ValidationMetric:
        """Persist mathematical validation evaluations for an explanation."""
        metric = ValidationMetric(
            explanation_id=explanation_id,
            completeness=completeness,
            consistency=consistency,
            fidelity=fidelity,
            simplicity=simplicity,
            temporal_stability=temporal_stability
        )
        self.session.add(metric)
        await self.session.flush()
        return metric

    async def get_metrics_by_explanation(self, explanation_id: UUID) -> List[ValidationMetric]:
        """Fetch mathematical validation metrics logged under an explanation."""
        query = select(ValidationMetric).filter(ValidationMetric.explanation_id == explanation_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())
