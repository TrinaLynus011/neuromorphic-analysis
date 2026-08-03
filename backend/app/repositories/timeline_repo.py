from datetime import datetime
from typing import List, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_
from app.repositories.base import BaseRepository
from app.database.models.events import PatientEvent

class TimelineRepository(BaseRepository[PatientEvent]):
    """Timeline Repository querying chronological logs of patient activities."""
    
    def __init__(self, session: AsyncSession):
        super().__init__(model=PatientEvent, session=session)

    async def get_patient_timeline(
        self,
        patient_id: UUID,
        event_type_name: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 50,
        last_id: Optional[UUID] = None
    ) -> List[PatientEvent]:
        """
        Fetch patient events ordered chronologically (latest first).
        Implements cursor-based pagination via last_id for high-frequency streams.
        """
        query = select(self.model).filter(self.model.patient_id == patient_id)
        
        # Filtering parameters
        filters = []
        if event_type_name:
            # Joins EventType registry table
            query = query.join(self.model.event_type)
            filters.append(self.model.event_type.has(name=event_type_name))
        if start_date:
            filters.append(self.model.created_at >= start_date)
        if end_date:
            filters.append(self.model.created_at <= end_date)
            
        # Cursor-based pagination filter
        if last_id:
            last_event = await self.get_by_id(last_id)
            if last_event:
                filters.append(self.model.created_at < last_event.created_at)

        if filters:
            query = query.filter(and_(*filters))

        query = query.order_by(self.model.created_at.desc()).limit(limit)
        result = await self.session.execute(query)
        return list(result.scalars().all())
