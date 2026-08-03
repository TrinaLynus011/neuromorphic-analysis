from datetime import datetime
from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.db_session import get_db_session
from app.dependencies.auth_deps import require_permissions
from app.services.timeline_service import TimelineService
from app.repositories.timeline_repo import TimelineRepository
from app.schemas.timeline import TimelineEventResponse
from app.database.models.auth import User

router = APIRouter(prefix="/timeline", tags=["Patient Timeline"])

@router.get("/{patient_id}", response_model=List[TimelineEventResponse])
async def get_patient_timeline(
    patient_id: UUID,
    category: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    limit: int = 50,
    last_id: Optional[UUID] = None,
    current_user: User = Depends(require_permissions(["read_patient"])),
    session: AsyncSession = Depends(get_db_session)
):
    """
    Query unified, chronological clinical patient timeline events.
    Supports filtering, pagination, date ranges, and categories.
    """
    repo = TimelineRepository(session)
    service = TimelineService(repo)
    try:
        return await service.fetch_timeline(
            patient_id=patient_id,
            category=category,
            start_date=start_date,
            end_date=end_date,
            limit=limit,
            last_id=last_id
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Timeline fetch failed: {str(exc)}"
        )
