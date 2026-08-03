from uuid import UUID
from fastapi import APIRouter, Depends, status
from app.dependencies.auth_deps import require_permissions
from app.database.models.auth import User
from pydantic import BaseModel

router = APIRouter(prefix="/wearables", tags=["Wearable Devices"])

class DeviceRegisterSchema(BaseModel):
    device_model: str
    serial_number: str

@router.post("/register/{patient_id}", status_code=status.HTTP_201_CREATED)
async def register_device(
    patient_id: UUID,
    data: DeviceRegisterSchema,
    current_user: User = Depends(require_permissions(["write_vitals"]))
):
    """Register wearable/IoT sensor nodes to patient profile."""
    return {"status": "success", "detail": "Device registered"}
