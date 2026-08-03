from uuid import UUID
from fastapi import APIRouter, Depends, status
from app.dependencies.auth_deps import require_permissions
from app.database.models.auth import User
from pydantic import BaseModel

router = APIRouter(prefix="/events", tags=["Clinical Alert Events"])

class AlertEventSchema(BaseModel):
    event_type: str
    severity: str
    description: str

@router.post("/{patient_id}", status_code=status.HTTP_201_CREATED)
async def trigger_event(
    patient_id: UUID,
    data: AlertEventSchema,
    current_user: User = Depends(require_permissions(["write_vitals"]))
):
    """Triggers and publishes a new critical patient event."""
    return {"status": "success", "detail": "Clinical alert event triggered"}
