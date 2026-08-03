from datetime import datetime
from typing import List, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.repositories.base import BaseRepository
from app.database.models.vitals import HeartRate, BloodPressure

class VitalsRepository:
    """Vitals Repository coordinating time-series physiological data streams."""
    
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_heart_rate_history(
        self, patient_id: UUID, start_time: datetime, end_time: datetime
    ) -> List[HeartRate]:
        """Query heart rate history within a temporal window."""
        query = (
            select(HeartRate)
            .filter(
                HeartRate.patient_id == patient_id,
                HeartRate.recorded_at >= start_time,
                HeartRate.recorded_at <= end_time
            )
            .order_by(HeartRate.recorded_at.asc())
        )
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_heart_rate(self, heart_rate: HeartRate) -> HeartRate:
        """Persist a new heart rate observation to database."""
        self.session.add(heart_rate)
        await self.session.flush()
        return heart_rate

    async def get_latest_blood_pressure(self, patient_id: UUID) -> Optional[BloodPressure]:
        """Fetch the single latest blood pressure reading."""
        query = (
            select(BloodPressure)
            .filter(BloodPressure.patient_id == patient_id)
            .order_by(BloodPressure.recorded_at.desc())
            .limit(1)
        )
        result = await self.session.execute(query)
        return result.scalars().first()
