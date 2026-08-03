from datetime import datetime
from typing import List, Optional
from uuid import UUID
from app.repositories.timeline_repo import TimelineRepository
from app.database.models.events import PatientEvent

class TimelineService:
    """Timeline Service managing patient chronological records and event ingestion."""
    
    def __init__(self, timeline_repo: TimelineRepository):
        self.timeline_repo = timeline_repo

    async def fetch_timeline(
        self,
        patient_id: UUID,
        category: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 50,
        last_id: Optional[UUID] = None
    ) -> List[PatientEvent]:
        """Fetch patient timeline logs using filters and pagination."""
        return await self.timeline_repo.get_patient_timeline(
            patient_id=patient_id,
            event_type_name=category,
            start_date=start_date,
            end_date=end_date,
            limit=limit,
            last_id=last_id
        )

    async def ingest_clinical_event(
        self,
        patient_id: UUID,
        event_type_id: UUID,
        severity_id: UUID,
        source_id: UUID,
        payload: dict
    ) -> PatientEvent:
        """Create and persist a new timeline event."""
        event = PatientEvent(
            patient_id=patient_id,
            event_type_id=event_type_id,
            severity_id=severity_id,
            source_id=source_id,
            payload=payload
        )
        return await self.timeline_repo.save(event)
