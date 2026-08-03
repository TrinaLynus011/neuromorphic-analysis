from typing import Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.repositories.base import BaseRepository
from app.database.models.clinical import Patient

class PatientRepository(BaseRepository[Patient]):
    """Patient Repository providing EHR data-access mappings."""
    
    def __init__(self, session: AsyncSession):
        super().__init__(model=Patient, session=session)

    async def get_by_clinical_id(self, patient_id: str) -> Optional[Patient]:
        """Fetch patient record from PostgreSQL database matching patient_id string."""
        query = select(self.model).filter(
            self.model.patient_id == patient_id,
            self.model.is_deleted == False
        )
        result = await self.session.execute(query)
        return result.scalars().first()
