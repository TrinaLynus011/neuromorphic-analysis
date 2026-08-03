from typing import Optional, List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.repositories.base import BaseRepository
from app.database.models.federated import (
    FederationSession,
    HospitalNodeRegistry,
    FederatedModel,
    AggregationHistory,
    PrivacyBudget,
    CommunicationLog
)

class FederatedRepository(BaseRepository[FederationSession]):
    """
    Data-access repository for Federated Learning structures.
    """
    def __init__(self, session: AsyncSession):
        super().__init__(model=FederationSession, session=session)

    async def get_session(self, session_id: UUID) -> Optional[FederationSession]:
        query = select(self.model).filter(self.model.id == session_id).options(
            selectinload(self.model.models),
            selectinload(self.model.aggregations)
        )
        result = await self.session.execute(query)
        return result.scalars().first()

    async def get_hospital_by_name(self, name: str) -> Optional[HospitalNodeRegistry]:
        query = select(HospitalNodeRegistry).filter(HospitalNodeRegistry.hospital_name == name)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def get_hospital_by_id(self, node_id: UUID) -> Optional[HospitalNodeRegistry]:
        query = select(HospitalNodeRegistry).filter(HospitalNodeRegistry.id == node_id)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_hospital(self, node: HospitalNodeRegistry) -> HospitalNodeRegistry:
        self.session.add(node)
        await self.session.flush()
        return node

    async def get_active_hospitals(self) -> List[HospitalNodeRegistry]:
        query = select(HospitalNodeRegistry).filter(HospitalNodeRegistry.is_active == True)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_model(self, model: FederatedModel) -> FederatedModel:
        self.session.add(model)
        await self.session.flush()
        return model

    async def get_latest_model(self, session_id: UUID) -> Optional[FederatedModel]:
        query = select(FederatedModel).filter(
            FederatedModel.session_id == session_id
        ).order_by(FederatedModel.version.desc()).limit(1)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_aggregation(self, agg: AggregationHistory) -> AggregationHistory:
        self.session.add(agg)
        await self.session.flush()
        return agg

    async def get_aggregation_history(self, session_id: UUID) -> List[AggregationHistory]:
        query = select(AggregationHistory).filter(
            AggregationHistory.session_id == session_id
        ).order_by(AggregationHistory.round_num.asc())
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_privacy_budget(self, budget: PrivacyBudget) -> PrivacyBudget:
        self.session.add(budget)
        await self.session.flush()
        return budget

    async def get_privacy_budget(self, hospital_id: UUID) -> Optional[PrivacyBudget]:
        query = select(PrivacyBudget).filter(PrivacyBudget.hospital_id == hospital_id)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_comm_log(self, log: CommunicationLog) -> CommunicationLog:
        self.session.add(log)
        await self.session.flush()
        return log
