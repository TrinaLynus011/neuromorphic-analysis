from datetime import datetime
from typing import List, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.repositories.base import BaseRepository
from app.database.models.prediction import RiskPrediction, PredictionHistory, PredictionSnapshot

class RiskRepository(BaseRepository[RiskPrediction]):
    """Risk History Repository mapping predictions and attributions."""
    
    def __init__(self, session: AsyncSession):
        super().__init__(model=RiskPrediction, session=session)

    async def get_risk_trajectory(
        self, patient_id: UUID, limit: int = 50
    ) -> List[RiskPrediction]:
        """Fetch risk prediction records over time to map risk trajectories."""
        query = (
            select(self.model)
            .filter(self.model.patient_id == patient_id)
            .order_by(self.model.generated_at.desc())
            .limit(limit)
        )
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_history(self, history: PredictionHistory) -> PredictionHistory:
        """Log structured prediction tracking entries."""
        self.session.add(history)
        await self.session.flush()
        return history

    async def save_snapshot(self, snapshot: PredictionSnapshot) -> PredictionSnapshot:
        """Persist immutable patient feature snapshot state."""
        self.session.add(snapshot)
        await self.session.flush()
        return snapshot

    async def get_snapshot(self, prediction_id: UUID) -> Optional[PredictionSnapshot]:
        """Fetch feature states linked to a specific prediction."""
        query = select(PredictionSnapshot).filter(PredictionSnapshot.prediction_id == prediction_id)
        result = await self.session.execute(query)
        return result.scalars().first()
