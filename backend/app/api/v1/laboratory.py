from uuid import UUID
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies.db_session import get_db_session
from app.dependencies.auth_deps import require_permissions
from app.database.models.auth import User
from pydantic import BaseModel

router = APIRouter(prefix="/laboratory", tags=["Laboratory"])

class LabResultSchema(BaseModel):
    lab_test_id: UUID
    value_numerical: float
    recorded_at: str

@router.post("/{patient_id}", status_code=status.HTTP_201_CREATED)
async def record_lab_result(
    patient_id: UUID,
    data: LabResultSchema,
    current_user: User = Depends(require_permissions(["write_vitals"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Placeholder API logging clinical laboratory measurements."""
    return {"status": "success", "detail": "Lab result recorded"}
