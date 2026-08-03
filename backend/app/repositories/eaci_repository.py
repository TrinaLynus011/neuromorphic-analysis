from typing import Optional, List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func

from app.repositories.base import BaseRepository
from app.database.models.eaci import (
    EaciInferenceSession,
    EaciExecutionHistory,
    EaciBackendRegistry,
    EaciEnergyMetric,
    EaciLatencyMetric,
    EaciEventPriorityLog
)

class EaciRepository(BaseRepository[EaciInferenceSession]):
    """
    Data-access repository for Event-Based Adaptive Clinical Intelligence structures.
    """
    def __init__(self, session: AsyncSession):
        super().__init__(model=EaciInferenceSession, session=session)

    async def get_by_patient_id(self, patient_id: UUID) -> Optional[EaciInferenceSession]:
        query = select(self.model).filter(self.model.patient_id == patient_id)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_execution(self, exec_hist: EaciExecutionHistory) -> EaciExecutionHistory:
        self.session.add(exec_hist)
        await self.session.flush()
        return exec_hist

    async def get_execution_history(self, session_id: UUID, limit: int = 50) -> List[EaciExecutionHistory]:
        query = select(EaciExecutionHistory).filter(
            EaciExecutionHistory.session_id == session_id
        ).order_by(EaciExecutionHistory.created_at.desc()).limit(limit)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_backends(self) -> List[EaciBackendRegistry]:
        query = select(EaciBackendRegistry)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_backend_by_name(self, name: str) -> Optional[EaciBackendRegistry]:
        query = select(EaciBackendRegistry).filter(EaciBackendRegistry.backend_name == name)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_backend(self, backend: EaciBackendRegistry) -> EaciBackendRegistry:
        self.session.add(backend)
        await self.session.flush()
        return backend

    async def save_energy_metric(self, metric: EaciEnergyMetric) -> EaciEnergyMetric:
        self.session.add(metric)
        await self.session.flush()
        return metric

    async def save_latency_metric(self, metric: EaciLatencyMetric) -> EaciLatencyMetric:
        self.session.add(metric)
        await self.session.flush()
        return metric

    async def save_priority_log(self, log: EaciEventPriorityLog) -> EaciEventPriorityLog:
        self.session.add(log)
        await self.session.flush()
        return log

    async def get_accumulated_energy(self, session_id: UUID) -> float:
        query = select(func.sum(EaciEnergyMetric.total_energy_microjoules)).filter(
            EaciEnergyMetric.session_id == session_id
        )
        result = await self.session.execute(query)
        val = result.scalar()
        return float(val) if val is not None else 0.0

    async def get_avg_latency(self, session_id: UUID) -> float:
        query = select(func.avg(EaciLatencyMetric.total_latency_ms)).filter(
            EaciLatencyMetric.session_id == session_id
        )
        result = await self.session.execute(query)
        val = result.scalar()
        return float(val) if val is not None else 0.0
