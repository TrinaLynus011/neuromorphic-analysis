from uuid import UUID
from fastapi import APIRouter, Depends, status
from app.dependencies.auth_deps import require_permissions
from app.database.models.auth import User
from pydantic import BaseModel

router = APIRouter(prefix="/appointments", tags=["Appointments"])

class AppointmentSchema(BaseModel):
    physician_id: UUID
    appointment_date: str
    reason: str

@router.post("/{patient_id}", status_code=status.HTTP_201_CREATED)
async def schedule_appointment(
    patient_id: UUID,
    data: AppointmentSchema,
    current_user: User = Depends(require_permissions(["read_patient"]))
):
    """Schedule post-discharge patient follow-up appointments."""
    return {"status": "success", "detail": "Appointment scheduled"}
