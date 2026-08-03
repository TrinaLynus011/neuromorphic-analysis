from typing import List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.repositories.base import BaseRepository
from app.database.models.clinical import Admission

class AdmissionRepository(BaseRepository[Admission]):
    """Admission Repository mapping active hospital encounters."""
    
    def __init__(self, session: AsyncSession):
        super().__init__(model=Admission, session=session)

    async def list_active_admissions(self, limit: int = 100) -> List[Admission]:
        """List active/current hospital admissions."""
        query = select(self.model).filter(self.model.status == "active")
        result = await self.session.execute(query.limit(limit))
        return list(result.scalars().all())

    async def list_by_patient(self, patient_id: UUID) -> List[Admission]:
        """Fetch all admission encounters linked to a patient."""
        query = select(self.model).filter(self.model.patient_id == patient_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())
