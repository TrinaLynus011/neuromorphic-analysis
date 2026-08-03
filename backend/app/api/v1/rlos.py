from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies.db_session import get_db_session
from app.repositories.rlos_repo import RlosRepository
from app.services.rlos_service import RlosService
from app.schemas.rlos import (
    KnowledgeCreateRequest,
    KnowledgeResponse,
    ArchiveResponse,
    NotebookEntryResponse,
    PublicationRecordResponse,
    PatentRecordResponse,
    RoadmapResponse,
    SearchResponse
)

router = APIRouter(prefix="/lab", tags=["RLOS Research Laboratory Operating System"])

# Helper to load service
def get_rlos_service(session = Depends(get_db_session)) -> RlosService:
    repo = RlosRepository(session)
    return RlosService(repo)


@router.post("/knowledge", response_model=KnowledgeResponse, status_code=status.HTTP_201_CREATED)
async def create_knowledge_item(
    data: KnowledgeCreateRequest,
    service: RlosService = Depends(get_rlos_service),
    session = Depends(get_db_session)
):
    """
    POST /lab/knowledge
    Registers a new hypothesis, research question, lesson learned, or future idea.
    """
    try:
        res = await service.repo.save_knowledge(
            category=data.category,
            title=data.title,
            content=data.content,
            metadata_json=data.metadata_json
        )
        await session.commit()
        return res
    except Exception as e:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Registering knowledge entry failed: {str(e)}"
        )


@router.get("/archive", response_model=ArchiveResponse)
async def get_archive_details(
    project_name: str = "NeuCareFlow CPCI Research Project",
    service: RlosService = Depends(get_rlos_service)
):
    """
    GET /lab/archive
    Retrieves project roadmaps, contributors list, and timeline milestones.
    """
    archive = await service.repo.get_archive_by_project(project_name)
    if not archive:
        raise HTTPException(
            status_code=404,
            detail=f"Research project archive '{project_name}' not found. Initializing metadata first is recommended."
        )
    return archive


@router.get("/notebook", response_model=List[NotebookEntryResponse])
async def get_notebook_entries(
    limit: int = 50,
    service: RlosService = Depends(get_rlos_service)
):
    """
    GET /lab/notebook
    Retrieves chronological daily lab notebook logs.
    """
    entries = await service.repo.get_notebook_entries(limit=limit)
    return entries


@router.get("/publications", response_model=List[PublicationRecordResponse])
async def get_publications(
    service: RlosService = Depends(get_rlos_service)
):
    """
    GET /lab/publications
    Retrieves archived journal and conference publication submissions.
    """
    pubs = await service.repo.get_all_publications()
    return pubs


@router.get("/patents", response_model=List[PatentRecordResponse])
async def get_patents(
    service: RlosService = Depends(get_rlos_service)
):
    """
    GET /lab/patents
    Retrieves patent applications and commercialization assets.
    """
    pats = await service.repo.get_all_patents()
    return pats


@router.get("/roadmap", response_model=RoadmapResponse)
async def get_roadmap_details(
    project_name: str = "NeuCareFlow CPCI Research Project",
    service: RlosService = Depends(get_rlos_service)
):
    """
    GET /lab/roadmap
    Retrieves roadmap milestones and progress tracker.
    """
    res = await service.get_roadmap(project_name)
    return res


@router.get("/search", response_model=SearchResponse)
async def search_laboratory_knowledge(
    query: str,
    service: RlosService = Depends(get_rlos_service)
):
    """
    GET /lab/search
    Performs case-insensitive searches across knowledge entries, daily notebooks, decisions, datasets, and SNN models.
    """
    res = await service.search_engine.search(query)
    return res


@router.post("/initialize", status_code=status.HTTP_201_CREATED)
async def initialize_lab_defaults(
    service: RlosService = Depends(get_rlos_service),
    session = Depends(get_db_session)
):
    """
    POST /lab/initialize
    Bootstraps all default laboratory archives, contributor assignments, trained models, datasets, decisions, and knowledge trees.
    """
    try:
        res = await service.initialize_laboratory_metadata()
        await session.commit()
        return res
    except Exception as e:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Initialization of laboratory defaults failed: {str(e)}"
        )
