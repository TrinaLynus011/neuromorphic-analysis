from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.db_session import get_db_session
from app.dependencies.auth_deps import require_permissions
from app.repositories.admission_repo import AdmissionRepository
from app.schemas.clinical import AdmissionCreate, AdmissionResponse
from app.database.models.clinical import Admission
from app.database.models.auth import User

router = APIRouter(prefix="/admissions", tags=["Admissions"])

@router.post("/", response_model=AdmissionResponse, status_code=status.HTTP_201_CREATED)
async def create_admission(
    data: AdmissionCreate,
    current_user: User = Depends(require_permissions(["read_patient"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Logs a new patient hospital admission encounter."""
    repo = AdmissionRepository(session)
    admission = Admission(
        patient_id=data.patient_id,
        hospital_id=data.hospital_id,
        department_id=data.department_id,
        care_team_id=data.care_team_id,
        admit_date=data.admit_date,
        reason=data.reason,
        status="active"
    )
    await repo.save(admission)
    await session.commit()
    return admission

@router.get("/active", response_model=List[AdmissionResponse])
async def list_active_admissions(
    limit: int = 50,
    current_user: User = Depends(require_permissions(["read_patient"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Lists current active admissions."""
    repo = AdmissionRepository(session)
    return await repo.list_active_admissions(limit=limit)

@router.get("/patient/{patient_id}", response_model=List[AdmissionResponse])
async def list_patient_admissions(
    patient_id: UUID,
    current_user: User = Depends(require_permissions(["read_patient"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Lists all admission history events for a specific patient."""
    repo = AdmissionRepository(session)
    return await repo.list_by_patient(patient_id)
