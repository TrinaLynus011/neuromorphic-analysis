from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.dependencies.db_session import get_db_session
from app.dependencies.auth_deps import require_permissions
from app.schemas.clinical import DischargeCreate, DischargeResponse
from app.database.models.clinical import Discharge, Admission
from app.database.models.auth import User

router = APIRouter(prefix="/discharges", tags=["Discharges"])

@router.post("/", response_model=DischargeResponse, status_code=status.HTTP_201_CREATED)
async def discharge_patient(
    data: DischargeCreate,
    current_user: User = Depends(require_permissions(["read_patient"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Processes patient discharge, transitioning admission status."""
    # Find active admission
    result = await session.execute(
        select(Admission).filter(Admission.id == data.admission_id)
    )
    admission = result.scalars().first()
    if not admission or admission.status != "active":
        raise HTTPException(status_code=400, detail="Active admission record not found")

    # Update admission status
    admission.status = "discharged"
    
    discharge = Discharge(
        admission_id=data.admission_id,
        discharge_date=data.discharge_date,
        diagnosis_at_discharge=data.diagnosis_at_discharge,
        status="discharged"
    )
    session.add(discharge)
    await session.commit()
    return discharge
