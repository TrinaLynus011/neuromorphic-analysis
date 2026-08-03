from datetime import datetime
from typing import List, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from app.repositories.base import BaseRepository
from app.database.models.recommendation import (
    Recommendation,
    RecommendationAction,
    RecommendationExecution,
    ClinicalRule,
    RecommendationHistory
)

class RecommendationRepository(BaseRepository[Recommendation]):
    """Repository managing Clinical Decisions and Intervention Recommendations."""

    def __init__(self, session: AsyncSession):
        super().__init__(model=Recommendation, session=session)

    async def get_active_recommendations(self, patient_id: UUID) -> List[Recommendation]:
        """Fetch active (pending/approved but not completed/rejected) recommendations with actions."""
        query = (
            select(self.model)
            .filter(
                self.model.patient_id == patient_id,
                self.model.status.in_(["pending", "approved"])
            )
            .options(
                selectinload(self.model.actions).selectinload(RecommendationAction.executions)
            )
            .order_by(self.model.created_at.desc())
        )
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_recommendation_history(self, patient_id: UUID) -> List[Recommendation]:
        """Fetch all historical recommendations for a patient, preloaded with actions/executions."""
        query = (
            select(self.model)
            .filter(self.model.patient_id == patient_id)
            .options(
                selectinload(self.model.actions).selectinload(RecommendationAction.executions),
                selectinload(self.model.history)
            )
            .order_by(self.model.created_at.desc())
        )
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_recommendation_by_id(self, id: UUID) -> Optional[Recommendation]:
        """Fetch a specific recommendation preloaded with nested relationships."""
        query = (
            select(self.model)
            .filter(self.model.id == id)
            .options(
                selectinload(self.model.actions).selectinload(RecommendationAction.executions),
                selectinload(self.model.history)
            )
        )
        result = await self.session.execute(query)
        return result.scalars().first()

    async def get_active_rules(self) -> List[ClinicalRule]:
        """Retrieve all active decision guideline rules."""
        query = select(ClinicalRule).filter(ClinicalRule.is_active == True)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_rule(self, rule: ClinicalRule) -> ClinicalRule:
        """Persist or update a clinical decision support rule."""
        self.session.add(rule)
        await self.session.flush()
        return rule

    async def get_rule_by_id(self, rule_id: UUID) -> Optional[ClinicalRule]:
        """Retrieve a specific clinical decision support rule by ID."""
        query = select(ClinicalRule).filter(ClinicalRule.id == rule_id)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_action(self, action: RecommendationAction) -> RecommendationAction:
        """Persist a recommendation action detail."""
        self.session.add(action)
        await self.session.flush()
        return action

    async def save_execution(self, execution: RecommendationExecution) -> RecommendationExecution:
        """Persist execution log entry."""
        self.session.add(execution)
        await self.session.flush()
        return execution

    async def save_history(self, history: RecommendationHistory) -> RecommendationHistory:
        """Persist recommendation history tracking log."""
        self.session.add(history)
        await self.session.flush()
        return history

    async def get_outcomes(self, patient_id: UUID) -> List[RecommendationHistory]:
        """Fetch all outcome tracking records for a patient."""
        query = (
            select(RecommendationHistory)
            .filter(
                RecommendationHistory.patient_id == patient_id,
                RecommendationHistory.outcome_status.isnot(None)
            )
            .order_by(RecommendationHistory.timestamp.desc())
        )
        result = await self.session.execute(query)
        return list(result.scalars().all())
