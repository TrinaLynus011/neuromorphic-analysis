from typing import Optional, List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.repositories.base import BaseRepository
from app.database.models.claco import (
    ClacoLearningPolicy,
    ClacoPolicyHistory,
    ClacoRewardHistory,
    ClacoFeedbackLog,
    ClacoOutcomeHistory,
    ClacoLearningMetric,
    ClacoOptimizationHistory
)

class ClacoRepository(BaseRepository[ClacoLearningPolicy]):
    """
    Data-access repository for Continuous Learning & Adaptive Care Optimization.
    """
    def __init__(self, session: AsyncSession):
        super().__init__(model=ClacoLearningPolicy, session=session)

    async def get_active_policy(self) -> Optional[ClacoLearningPolicy]:
        query = select(self.model).filter(self.model.is_active == True)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def get_policies(self) -> List[ClacoLearningPolicy]:
        query = select(self.model).order_by(self.model.version.desc())
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_policy_by_version(self, version: str) -> Optional[ClacoLearningPolicy]:
        query = select(self.model).filter(self.model.version == version)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_policy(self, policy: ClacoLearningPolicy) -> ClacoLearningPolicy:
        self.session.add(policy)
        await self.session.flush()
        return policy

    async def save_policy_history(self, hist: ClacoPolicyHistory) -> ClacoPolicyHistory:
        self.session.add(hist)
        await self.session.flush()
        return hist

    async def save_reward(self, reward: ClacoRewardHistory) -> ClacoRewardHistory:
        self.session.add(reward)
        await self.session.flush()
        return reward

    async def get_rewards(self, limit: int = 50) -> List[ClacoRewardHistory]:
        query = select(ClacoRewardHistory).order_by(ClacoRewardHistory.created_at.desc()).limit(limit)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_feedback(self, feedback: ClacoFeedbackLog) -> ClacoFeedbackLog:
        self.session.add(feedback)
        await self.session.flush()
        return feedback

    async def save_outcome(self, outcome: ClacoOutcomeHistory) -> ClacoOutcomeHistory:
        self.session.add(outcome)
        await self.session.flush()
        return outcome

    async def get_outcomes(self, limit: int = 50) -> List[ClacoOutcomeHistory]:
        query = select(ClacoOutcomeHistory).order_by(ClacoOutcomeHistory.created_at.desc()).limit(limit)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_learning_metric(self, metric: ClacoLearningMetric) -> ClacoLearningMetric:
        self.session.add(metric)
        await self.session.flush()
        return metric

    async def get_learning_metrics(self, limit: int = 50) -> List[ClacoLearningMetric]:
        query = select(ClacoLearningMetric).order_by(ClacoLearningMetric.created_at.desc()).limit(limit)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_optimization(self, opt: ClacoOptimizationHistory) -> ClacoOptimizationHistory:
        self.session.add(opt)
        await self.session.flush()
        return opt
