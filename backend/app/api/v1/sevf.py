from uuid import UUID
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.db_session import get_db_session
from app.repositories.sevf_repo import SevfRepository
from app.services.sevf_service import SevfService
from app.database.models import EvidenceRegistry, ReproducibilityLog, ValidationPublicationAsset

router = APIRouter(tags=["SEVF Scientific Evidence & Validation"])

# =========================================================================
# PYDANTIC SCHEMAS
# =========================================================================

class RunValidationRequest(BaseModel):
    project_name: str
    seed: Optional[int] = 42

# =========================================================================
# ENDPOINTS
# =========================================================================

@router.post("/validation/run", status_code=status.HTTP_201_CREATED)
async def trigger_validation_run(
    data: RunValidationRequest,
    session: AsyncSession = Depends(get_db_session)
):
    """
    POST /validation/run
    Executes the statistical significance testing, calibration audits, and ablation loops.
    """
    try:
        repo = SevfRepository(session)
        service = SevfService(repo)

        run = await service.execute_validation_pipeline(data.project_name, data.seed)
        await session.commit()

        return {
            "status": "success",
            "run_id": str(run.id),
            "project_name": run.project_name,
            "execution_status": run.status,
            "timestamp": run.created_at.isoformat()
        }
    except Exception as e:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Validation pipeline run failed: {str(e)}"
        )


@router.get("/validation/report", status_code=status.HTTP_200_OK)
async def get_validation_evidence_report(
    run_id: UUID,
    session: AsyncSession = Depends(get_db_session)
):
    """
    GET /validation/report
    Retrieves evidence records detailing publication/patent readiness indicators.
    """
    query = select(EvidenceRegistry).filter(EvidenceRegistry.run_id == run_id)
    result = await session.execute(query)
    ev = result.scalars().first()
    if not ev:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Evidence report for validation run '{run_id}' not found."
        )

    return {
        "run_id": str(ev.run_id),
        "evidence_type": ev.evidence_type,
        "title": ev.title,
        "summary": ev.summary,
        "patent_readiness_score": ev.patent_readiness_score,
        "publication_readiness_score": ev.publication_readiness_score
    }


@router.get("/validation/statistics", status_code=status.HTTP_200_OK)
async def get_validation_statistics(
    run_id: UUID,
    session: AsyncSession = Depends(get_db_session)
):
    """
    GET /validation/statistics
    Retrieves p-values, statistics, bootstrap confidence intervals, and power stats.
    """
    repo = SevfRepository(session)
    service = SevfService(repo)
    return await service.get_run_statistics(run_id)


@router.get("/validation/ablation", status_code=status.HTTP_200_OK)
async def get_validation_ablation(
    run_id: UUID,
    session: AsyncSession = Depends(get_db_session)
):
    """
    GET /validation/ablation
    Retrieves step-wise model metrics for incremental module additions.
    """
    repo = SevfRepository(session)
    service = SevfService(repo)
    return await service.get_run_ablation_table(run_id)


@router.get("/validation/reproducibility", status_code=status.HTTP_200_OK)
async def get_validation_reproducibility(
    run_id: UUID,
    session: AsyncSession = Depends(get_db_session)
):
    """
    GET /validation/reproducibility
    Verifies Python dependency hashes, seeds, and repeatability status.
    """
    query = select(ReproducibilityLog).filter(ReproducibilityLog.run_id == run_id)
    result = await session.execute(query)
    logs = list(result.scalars().all())

    return [
        {
            "dataset_version": l.dataset_version,
            "random_seed": l.random_seed,
            "python_version": l.python_version,
            "dependencies_hash": l.dependencies_hash,
            "repeatability_verified": l.repeatability_verified
        } for l in logs
    ]


@router.get("/validation/evidence", status_code=status.HTTP_200_OK)
async def get_validation_publication_evidence(
    run_id: UUID,
    session: AsyncSession = Depends(get_db_session)
):
    """
    GET /validation/evidence
    Returns LaTeX tables, SVGs, and Forest plots for peer-review drafts.
    """
    query = select(ValidationPublicationAsset).filter(ValidationPublicationAsset.run_id == run_id)
    result = await session.execute(query)
    assets = list(result.scalars().all())

    return [
        {
            "asset_name": a.asset_name,
            "asset_type": a.asset_type,
            "raw_content": a.raw_content
        } for a in assets
    ]
