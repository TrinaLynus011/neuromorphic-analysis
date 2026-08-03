from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.db_session import get_db_session
from app.dependencies.auth_deps import require_permissions, get_current_user, log_clinical_audit
from app.repositories.patient_repo import PatientRepository
from app.schemas.clinical import PatientCreate, PatientResponse
from app.database.models.clinical import Patient
from app.database.models.auth import User

router = APIRouter(prefix="/patients", tags=["Patients"])

@router.post("/", response_model=PatientResponse, status_code=status.HTTP_201_CREATED)
async def create_patient(
    data: PatientCreate,
    current_user: User = Depends(require_permissions(["read_patient"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Creates a new patient profile, logging clinical audits."""
    repo = PatientRepository(session)
    existing = await repo.get_by_clinical_id(data.patient_id)
    if existing:
        raise HTTPException(status_code=400, detail="Patient clinical ID already exists")
        
    patient = Patient(
        patient_id=data.patient_id,
        name=data.name, # Encrypted at app-level before save in fully realized setup
        age=data.age,
        gender=data.gender,
        date_of_birth=data.date_of_birth,
        encrypted_ssn=data.encrypted_ssn,
        primary_physician_id=data.primary_physician_id
    )
    await repo.save(patient)
    await session.commit()
    
    # Audit log trigger
    await log_clinical_audit(
        action="CREATE",
        table_name="clinical_patients",
        row_id=str(patient.id),
        new_values=data.dict(),
        current_user=current_user,
        session=session
    )
    await session.commit()
    return patient

@router.get("/{id}", response_model=PatientResponse)
async def get_patient(
    id: UUID,
    current_user: User = Depends(require_permissions(["read_patient"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Fetches a patient's clinical file by database UUID."""
    repo = PatientRepository(session)
    patient = await repo.get_by_id(id)
    if not patient or patient.is_deleted:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient

@router.get("/", response_model=List[PatientResponse])
async def list_patients(
    limit: int = 50,
    offset: int = 0,
    current_user: User = Depends(require_permissions(["read_patient"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Lists active, non-soft-deleted patient profiles."""
    repo = PatientRepository(session)
    return await repo.list_all(limit=limit, offset=offset)
