from typing import Optional, List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.repositories.base import BaseRepository
from app.database.models.digital_twin import (
    DigitalTwin,
    TwinState,
    TwinSnapshot,
    TwinHistory,
    TwinForecast,
    TwinSimulation,
    TwinSynchronizationLog,
    TwinEvaluationMetric
)

class TwinRepository(BaseRepository[DigitalTwin]):
    """
    Twin Repository providing CCDT data-access mappings.
    """
    def __init__(self, session: AsyncSession):
        super().__init__(model=DigitalTwin, session=session)

    async def get_by_patient_id(self, patient_id: UUID) -> Optional[DigitalTwin]:
        """Fetch digital twin registration matching patient_id UUID."""
        query = select(self.model).filter(
            self.model.patient_id == patient_id
        ).options(
            selectinload(self.model.states),
            selectinload(self.model.forecasts),
            selectinload(self.model.simulations)
        )
        result = await self.session.execute(query)
        return result.scalars().first()

    async def get_latest_state(self, twin_id: UUID) -> Optional[TwinState]:
        """Fetch the latest active state vector for a digital twin."""
        query = select(TwinState).filter(
            TwinState.twin_id == twin_id
        ).order_by(TwinState.created_at.desc()).limit(1)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def get_history(self, twin_id: UUID, limit: int = 50) -> List[TwinHistory]:
        """Fetch chronological state logs for replay or trending."""
        query = select(TwinHistory).filter(
            TwinHistory.twin_id == twin_id
        ).order_by(TwinHistory.recorded_at.desc()).limit(limit)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_latest_forecast(self, twin_id: UUID) -> Optional[TwinForecast]:
        """Fetch the latest projected risk trajectory."""
        query = select(TwinForecast).filter(
            TwinForecast.twin_id == twin_id
        ).order_by(TwinForecast.created_at.desc()).limit(1)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_state(self, state: TwinState) -> TwinState:
        self.session.add(state)
        await self.session.flush()
        return state

    async def save_history(self, history: TwinHistory) -> TwinHistory:
        self.session.add(history)
        await self.session.flush()
        return history

    async def save_snapshot(self, snapshot: TwinSnapshot) -> TwinSnapshot:
        self.session.add(snapshot)
        await self.session.flush()
        return snapshot

    async def get_snapshot_by_name(self, twin_id: UUID, name: str) -> Optional[TwinSnapshot]:
        query = select(TwinSnapshot).filter(
            TwinSnapshot.twin_id == twin_id,
            TwinSnapshot.snapshot_name == name
        )
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_forecast(self, forecast: TwinForecast) -> TwinForecast:
        self.session.add(forecast)
        await self.session.flush()
        return forecast

    async def save_simulation(self, simulation: TwinSimulation) -> TwinSimulation:
        self.session.add(simulation)
        await self.session.flush()
        return simulation

    async def save_sync_log(self, log: TwinSynchronizationLog) -> TwinSynchronizationLog:
        self.session.add(log)
        await self.session.flush()
        return log

    async def save_evaluation(self, eval_metric: TwinEvaluationMetric) -> TwinEvaluationMetric:
        self.session.add(eval_metric)
        await self.session.flush()
        return eval_metric

    async def get_evaluation_metrics(self, twin_id: UUID) -> List[TwinEvaluationMetric]:
        query = select(TwinEvaluationMetric).filter(TwinEvaluationMetric.twin_id == twin_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())
