from uuid import UUID
from fastapi import APIRouter, Depends, status
from app.dependencies.auth_deps import require_permissions
from app.database.models.auth import User
from pydantic import BaseModel

router = APIRouter(prefix="/medication", tags=["Medications"])

class MedicationOrderSchema(BaseModel):
    drug_id: UUID
    dosage: str
    frequency: str

@router.post("/order/{patient_id}", status_code=status.HTTP_201_CREATED)
async def create_medication_order(
    patient_id: UUID,
    data: MedicationOrderSchema,
    current_user: User = Depends(require_permissions(["write_vitals"]))
):
    """Placeholder API tracking inpatient drug prescriptions."""
    return {"status": "success", "detail": "Medication order created"}
