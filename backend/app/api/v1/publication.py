from uuid import UUID
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies.db_session import get_db_session
from app.repositories.publication_repo import PublicationRepository
from app.services.publication_service import PublicationService
from app.schemas.publication import (
    PublicationGenerateRequest,
    PublicationGenerateResponse,
    ManuscriptResponse,
    PublicationFigureResponse,
    PublicationTableResponse,
    ArtifactRegistryResponse,
    ChecklistResponse
)

router = APIRouter(prefix="/publication", tags=["RPAF Research Publication Automation Framework"])

# Helper to load service
def get_pub_service(session = Depends(get_db_session)) -> PublicationService:
    repo = PublicationRepository(session)
    return PublicationService(repo)


@router.post("/generate", response_model=PublicationGenerateResponse, status_code=status.HTTP_201_CREATED)
async def generate_publication(
    data: PublicationGenerateRequest,
    service: PublicationService = Depends(get_pub_service),
    session = Depends(get_db_session)
):
    """
    POST /publication/generate
    Compiles manuscript, tables, SVGs, and citations, persisting them in the database registry.
    """
    try:
        res = await service.generate_publication_package(
            project_id=data.project_id,
            custom_title=data.title,
            custom_authors=data.authors,
            venue=data.venue
        )
        await session.commit()
        return res
    except Exception as e:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Publication package generation failed: {str(e)}"
        )


@router.get("/manuscript", response_model=ManuscriptResponse)
async def get_manuscript(
    project_id: Optional[UUID] = None,
    service: PublicationService = Depends(get_pub_service)
):
    """
    GET /publication/manuscript
    Retrieves the compiled LaTeX manuscript document code and title details.
    """
    if not project_id:
        # Fallback to the latest project
        projects = await service.repo.list_all(limit=1)
        if not projects:
            raise HTTPException(status_code=status.HTTP_444_NOT_FOUND if hasattr(status, "HTTP_444_NOT_FOUND") else 404, detail="No publication projects found. Run /generate first.")
        project_id = projects[0].id

    m = await service.repo.get_manuscript_by_project(project_id)
    if not m:
        raise HTTPException(status_code=404, detail=f"No manuscript found for project {project_id}.")
    return m


@router.get("/figures", response_model=List[PublicationFigureResponse])
async def get_figures(
    project_id: Optional[UUID] = None,
    service: PublicationService = Depends(get_pub_service)
):
    """
    GET /publication/figures
    Retrieves the 10 generated vector graphics (SVG) with captions for system modules.
    """
    if not project_id:
        projects = await service.repo.list_all(limit=1)
        if not projects:
            raise HTTPException(status_code=404, detail="No publication projects found. Run /generate first.")
        project_id = projects[0].id

    figs = await service.repo.get_figures_by_project(project_id)
    return figs


@router.get("/tables", response_model=List[PublicationTableResponse])
async def get_tables(
    project_id: Optional[UUID] = None,
    service: PublicationService = Depends(get_pub_service)
):
    """
    GET /publication/tables
    Retrieves LaTeX tables and Structured JSON cell data.
    """
    if not project_id:
        projects = await service.repo.list_all(limit=1)
        if not projects:
            raise HTTPException(status_code=404, detail="No publication projects found. Run /generate first.")
        project_id = projects[0].id

    tables = await service.repo.get_tables_by_project(project_id)
    return tables


@router.get("/artifacts", response_model=List[ArtifactRegistryResponse])
async def get_artifacts(
    project_id: Optional[UUID] = None,
    service: PublicationService = Depends(get_pub_service)
):
    """
    GET /publication/artifacts
    Retrieves reproducibility packages, READMEs, installation logs, and environment snapshot configurations.
    """
    if not project_id:
        projects = await service.repo.list_all(limit=1)
        if not projects:
            raise HTTPException(status_code=404, detail="No publication projects found. Run /generate first.")
        project_id = projects[0].id

    artifacts = await service.repo.get_artifacts_by_project(project_id)
    return artifacts


@router.get("/checklist", response_model=ChecklistResponse)
async def get_checklist(
    project_id: Optional[UUID] = None,
    service: PublicationService = Depends(get_pub_service)
):
    """
    GET /publication/checklist
    Triggers pre-flight validation checklist, checking references, figure captions, and artifact consistency.
    """
    if not project_id:
        projects = await service.repo.list_all(limit=1)
        if not projects:
            raise HTTPException(status_code=404, detail="No publication projects found. Run /generate first.")
        project_id = projects[0].id

    manuscript = await service.repo.get_manuscript_by_project(project_id)
    figures = await service.repo.get_figures_by_project(project_id)
    tables = await service.repo.get_tables_by_project(project_id)
    references = await service.repo.get_references_by_project(project_id)
    artifacts = await service.repo.get_artifacts_by_project(project_id)

    checklist = service.submissions.run_checklist_audit(
        project_id=project_id,
        manuscript=manuscript,
        figures=figures,
        tables=tables,
        references=references,
        artifacts=artifacts
    )
    return checklist
