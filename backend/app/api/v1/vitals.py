from datetime import datetime, timezone, timedelta
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.db_session import get_db_session
from app.dependencies.auth_deps import require_permissions
from app.repositories.vitals_repo import VitalsRepository
from app.schemas.vitals import HeartRateSchema, TemperatureSchema
from app.database.models.vitals import HeartRate
from app.database.models.auth import User

router = APIRouter(prefix="/vitals", tags=["Vitals"])

@router.post("/heart-rate/{patient_id}", response_model=HeartRateSchema, status_code=status.HTTP_201_CREATED)
async def log_heart_rate(
    patient_id: UUID,
    data: HeartRateSchema,
    current_user: User = Depends(require_permissions(["write_vitals"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Logs patient heart rate observation."""
    repo = VitalsRepository(session)
    hr = HeartRate(
        patient_id=patient_id,
        value=data.value,
        recorded_at=data.recorded_at
    )
    await repo.save_heart_rate(hr)
    await session.commit()
    return hr

@router.get("/heart-rate/{patient_id}", response_model=List[HeartRateSchema])
async def get_heart_rate_history(
    patient_id: UUID,
    hours: int = 24,
    current_user: User = Depends(require_permissions(["read_patient"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Fetches historical heart rate logs for trending analysis."""
    repo = VitalsRepository(session)
    end = datetime.now(timezone.utc)
    start = end - timedelta(hours=hours)
    return await repo.get_heart_rate_history(patient_id, start, end)
