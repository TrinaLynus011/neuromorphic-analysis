from typing import Dict, Any, List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies.db_session import get_db_session
from app.repositories.crttf_repo import CrttfRepository
from app.services.crttf_service import CrttfService
from app.schemas.crttf import (
    TRLAssessmentResponse,
    BusinessModelResponse,
    LicensingAssetResponse,
    PartnerResponse,
    DeploymentPlanResponse,
    CRTTFReportResponse
)

router = APIRouter(prefix="/commercialization", tags=["CRTTF Commercialization, Regulatory Strategy & Technology Transfer Framework"])

# Helper to load service
def get_crttf_service(session = Depends(get_db_session)) -> CrttfService:
    repo = CrttfRepository(session)
    return CrttfService(repo)


@router.post("/initialize", status_code=status.HTTP_201_CREATED)
async def initialize_crttf_defaults(
    service: CrttfService = Depends(get_crttf_service),
    session = Depends(get_db_session)
):
    """
    POST /commercialization/initialize
    Bootstraps all default TRL levels, licensing assets, partner databases, and canvas models.
    """
    try:
        res = await service.initialize_commercialization_metadata()
        await session.commit()
        return res
    except Exception as e:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Initialization of commercialization defaults failed: {str(e)}"
        )


@router.get("/readiness", response_model=Dict[str, Any])
async def get_readiness_audit(
    project_id: Optional[UUID] = None,
    service: CrttfService = Depends(get_crttf_service)
):
    """
    GET /commercialization/readiness
    Retrieves the TRL score sheet, clinical, operational, deployment, and support readiness status.
    """
    if not project_id:
        projects = await service.repo.list_all(limit=1)
        if not projects:
            raise HTTPException(status_code=404, detail="No commercialization projects found. Run /initialize first.")
        project_id = projects[0].id

    res = await service.get_technology_readiness_report(project_id)
    return res


@router.get("/business", response_model=BusinessModelResponse)
async def get_business_model_canvas(
    project_id: Optional[UUID] = None,
    service: CrttfService = Depends(get_crttf_service)
):
    """
    GET /commercialization/business
    Retrieves the Business Model Canvas structure, cost structures, and revenue streams.
    """
    if not project_id:
        projects = await service.repo.list_all(limit=1)
        if not projects:
            raise HTTPException(status_code=404, detail="No commercialization projects found. Run /initialize first.")
        project_id = projects[0].id

    canvas = await service.repo.get_business_model_by_project(project_id)
    if not canvas:
        raise HTTPException(status_code=404, detail="No business model canvas recorded for this project.")
    return canvas


@router.get("/licensing", response_model=List[LicensingAssetResponse])
async def get_licensing_assets(
    project_id: Optional[UUID] = None,
    service: CrttfService = Depends(get_crttf_service)
):
    """
    GET /commercialization/licensing
    Retrieves pricing strategies and licensing parameters.
    """
    if not project_id:
        projects = await service.repo.list_all(limit=1)
        if not projects:
            raise HTTPException(status_code=404, detail="No commercialization projects found. Run /initialize first.")
        project_id = projects[0].id

    assets = await service.repo.get_licensing_assets_by_project(project_id)
    return assets


@router.get("/partners", response_model=List[PartnerResponse])
async def get_partners_list(
    project_id: Optional[UUID] = None,
    service: CrttfService = Depends(get_crttf_service)
):
    """
    GET /commercialization/partners
    Retrieves clinical, telehealth, and manufacturing partner records.
    """
    if not project_id:
        projects = await service.repo.list_all(limit=1)
        if not projects:
            raise HTTPException(status_code=404, detail="No commercialization projects found. Run /initialize first.")
        project_id = projects[0].id

    parts = await service.repo.get_partners_by_project(project_id)
    return parts


@router.get("/roadmap", response_model=Dict[str, Any])
async def get_roadmap_details(
    service: CrttfService = Depends(get_crttf_service)
):
    """
    GET /commercialization/roadmap
    Retrieves target customer personas, feature timelines, and competitive positioning.
    """
    return service.get_commercialization_roadmap()


@router.get("/report", response_model=CRTTFReportResponse)
async def get_full_transfer_report(
    project_id: Optional[UUID] = None,
    service: CrttfService = Depends(get_crttf_service)
):
    """
    GET /commercialization/report
    Retrieves the complete Technology Transfer Package, Investor Brief, and Regulatory Plan checklists.
    """
    if not project_id:
        projects = await service.repo.list_all(limit=1)
        if not projects:
            raise HTTPException(status_code=404, detail="No commercialization projects found. Run /initialize first.")
        project_id = projects[0].id

    p = await service.repo.get_by_id(project_id)
    if not p:
        raise HTTPException(status_code=404, detail="Project not found.")

    trl = await service.get_technology_readiness_report(project_id)
    roadmap = service.get_commercialization_roadmap()
    licensing = await service.repo.get_licensing_assets_by_project(project_id)
    deployment = await service.repo.get_deployment_plans_by_project(project_id)
    brief = service.get_investor_brief()
    package = service.get_technology_transfer_package()
    reg = service.get_regulatory_planning()

    return {
        "project_id": project_id,
        "title": p.title,
        "technology_readiness_report": trl,
        "commercialization_roadmap": roadmap,
        "licensing_strategy": licensing,
        "deployment_strategy": deployment,
        "investor_brief": brief,
        "technology_transfer_package": package,
        "regulatory_planning": reg
    }
