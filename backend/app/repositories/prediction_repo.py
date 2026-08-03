from typing import Optional, List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.repositories.base import BaseRepository
from app.database.models.prediction import RiskPrediction

class PredictionRepository(BaseRepository[RiskPrediction]):
    """Prediction Repository providing queries for readmission risk scores."""
    
    def __init__(self, session: AsyncSession):
        super().__init__(model=RiskPrediction, session=session)

    async def get_latest_by_patient(self, patient_id: UUID) -> Optional[RiskPrediction]:
        """Fetch the single latest readmission risk prediction for a patient."""
        query = (
            select(self.model)
            .filter(self.model.patient_id == patient_id)
            .order_by(self.model.generated_at.desc())
            .limit(1)
        )
        result = await self.session.execute(query)
        return result.scalars().first()

    async def list_by_patient(self, patient_id: UUID, limit: int = 50) -> List[RiskPrediction]:
        """Fetch historical predictions list for trending timelines."""
        query = (
            select(self.model)
            .filter(self.model.patient_id == patient_id)
            .order_by(self.model.generated_at.desc())
            .limit(limit)
        )
        result = await self.session.execute(query)
        return list(result.scalars().all())
