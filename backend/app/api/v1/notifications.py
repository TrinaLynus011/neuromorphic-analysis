from uuid import UUID
from typing import Dict, Any, List
from fastapi import APIRouter, Depends, status
from pydantic import BaseModel
from app.dependencies.auth_deps import require_permissions
from app.services.notification_service import NotificationService
from app.database.models.auth import User

router = APIRouter(prefix="/notifications", tags=["Notification Engine"])

class NotificationDispatchSchema(BaseModel):
    message: str
    channel: str = "dashboard"

@router.post("/dispatch/{patient_id}", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED)
async def dispatch_notification(
    patient_id: UUID,
    data: NotificationDispatchSchema,
    current_user: User = Depends(require_permissions(["read_patient"]))
):
    """Placeholder endpoint dispatching SMS, Email or Clinician Alerts."""
    service = NotificationService()
    return await service.log_dispatch(patient_id, data.message, data.channel)

@router.get("/history/{patient_id}", response_model=List[Dict[str, Any]])
async def get_notification_history(
    patient_id: UUID,
    current_user: User = Depends(require_permissions(["read_patient"]))
):
    """Retrieve historical alert log dispatches for a patient."""
    service = NotificationService()
    return await service.fetch_patient_alerts(patient_id)
