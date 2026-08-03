from uuid import UUID
from datetime import datetime
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field

class TimelineEventBase(BaseModel):
    patient_id: UUID
    event_type_id: UUID
    severity_id: UUID
    source_id: UUID
    payload: Dict[str, Any] = Field(default_factory=dict, description="Metadata dictionary for event details")

class TimelineEventCreate(TimelineEventBase):
    pass

class TimelineEventResponse(TimelineEventBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class RiskComparisonResponse(BaseModel):
    predictions: Dict[str, Any]
    snapshots: Dict[str, Any]
    score_diff: float
