from uuid import UUID
from fastapi import APIRouter, Depends, status
from app.dependencies.auth_deps import require_permissions
from app.database.models.auth import User
from pydantic import BaseModel

router = APIRouter(prefix="/lifestyle", tags=["Lifestyle Logs"])

class ActivityLogSchema(BaseModel):
    steps_count: int
    calories_burned: float
    logged_date: str

@router.post("/{patient_id}", status_code=status.HTTP_201_CREATED)
async def log_activity(
    patient_id: UUID,
    data: ActivityLogSchema,
    current_user: User = Depends(require_permissions(["write_vitals"]))
):
    """Placeholder tracking patient steps, nutrition and lifestyle metrics."""
    return {"status": "success", "detail": "Lifestyle activity log added"}
