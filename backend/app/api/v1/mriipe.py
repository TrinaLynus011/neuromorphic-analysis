from typing import Dict, Any, List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies.db_session import get_db_session
from app.repositories.mriipe_repo import MriipeRepository
from app.services.mriipe_service import MriipeService
from app.schemas.mriipe import (
    EcosystemDashboardResponse,
    EcosystemResearchResponse,
    EcosystemPublicationsResponse,
    EcosystemPatentsResponse,
    EcosystemCommercializationResponse,
    EcosystemRoadmapResponse,
    EcosystemGovernanceResponse
)

router = APIRouter(prefix="/ecosystem", tags=["MRIIPE Master Research, Innovation & Intellectual Property Ecosystem"])

# Helper to load service
def get_mriipe_service(session = Depends(get_db_session)) -> MriipeService:
    repo = MriipeRepository(session)
    return MriipeService(repo)


@router.post("/initialize", status_code=status.HTTP_201_CREATED)
async def initialize_mriipe_defaults(
    service: MriipeService = Depends(get_mriipe_service),
    session = Depends(get_db_session)
):
    """
    POST /ecosystem/initialize
    Bootstraps all default knowledge nodes, edges, publications, patents, roadmaps, and evidence.
    """
    try:
        res = await service.initialize_master_ecosystem()
        await session.commit()
        return res
    except Exception as e:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Initialization of master ecosystem failed: {str(e)}"
        )


@router.get("/dashboard", response_model=EcosystemDashboardResponse)
async def get_dashboard_summary(
    registry_id: Optional[UUID] = None,
    service: MriipeService = Depends(get_mriipe_service)
):
    """
    GET /ecosystem/dashboard
    Retrieves global SNN accuracy stats, evidence counts, and tech readiness summary.
    """
    if not registry_id:
        registries = await service.repo.list_all(limit=1)
        if not registries:
            raise HTTPException(status_code=404, detail="No master registries found. Run /initialize first.")
        registry_id = registries[0].id

    res = await service.get_dashboard_summary(registry_id)
    return res


@router.get("/research", response_model=EcosystemResearchResponse)
async def get_research_portfolio(
    registry_id: Optional[UUID] = None,
    service: MriipeService = Depends(get_mriipe_service)
):
    """
    GET /ecosystem/research
    Retrieves semantic nodes, hypotheses trails, and experimental validation trace.
    """
    if not registry_id:
        registries = await service.repo.list_all(limit=1)
        if not registries:
            raise HTTPException(status_code=404, detail="No master registries found. Run /initialize first.")
        registry_id = registries[0].id

    themes = [
        {"theme": "Asynchronous Spiking Vital Telemetry Modulators", "questions": ["How can SNN power draws remain restricted below 100 uJ?"]},
        {"theme": "Homeostatic Physiological Digital Twin Trajectories", "questions": ["How does cardiovascular ODE parameter adjusting achieve DTW fidelity score?"]}
    ]
    hypotheses = [
        {"hypothesis": "Asynchronous delta modulators reduce active edge battery draw by up to 82%.", "status": "VERIFIED"}
    ]
    evidence = await service.repo.get_evidence_by_registry(registry_id)
    nodes = await service.repo.get_nodes_by_registry(registry_id)

    # Format nodes/evidence lists compatible with response schemas
    nodes_mapped = [{"id": n.id, "registry_id": n.registry_id, "label": n.label, "node_type": n.node_type, "properties": n.properties} for n in nodes]
    evidence_mapped = [{
        "id": e.id,
        "registry_id": e.registry_id,
        "requirement_code": e.requirement_code,
        "design_decision": e.design_decision,
        "experiment_id": e.experiment_id,
        "benchmark_outcome": e.benchmark_outcome,
        "validation_status": e.validation_status,
        "patent_claim_reference": e.patent_claim_reference
    } for e in evidence]

    return {
        "registry_id": registry_id,
        "themes": themes,
        "hypotheses": hypotheses,
        "experiments_traceability": evidence_mapped,
        "nodes": nodes_mapped
    }


@router.get("/publications", response_model=EcosystemPublicationsResponse)
async def get_publications_portfolio(
    registry_id: Optional[UUID] = None,
    service: MriipeService = Depends(get_mriipe_service)
):
    """
    GET /ecosystem/publications
    Retrieves archived conference/journal papers and supplementary Docker specs.
    """
    if not registry_id:
        registries = await service.repo.list_all(limit=1)
        if not registries:
            raise HTTPException(status_code=404, detail="No master registries found. Run /initialize first.")
        registry_id = registries[0].id

    pubs = await service.repo.get_publications_by_registry(registry_id)
    pubs_mapped = [{
        "id": p.id,
        "registry_id": p.registry_id,
        "title": p.title,
        "venue": p.venue,
        "status": p.status,
        "reviewer_responses": p.reviewer_responses,
        "supplementary_material": p.supplementary_material
    } for p in pubs]

    return {
        "registry_id": registry_id,
        "publications": pubs_mapped
    }


@router.get("/patents", response_model=EcosystemPatentsResponse)
async def get_patents_portfolio(
    registry_id: Optional[UUID] = None,
    service: MriipeService = Depends(get_mriipe_service)
):
    """
    GET /ecosystem/patents
    Retrieves the 9 patent families, continuation options, claims trees, and price models.
    """
    if not registry_id:
        registries = await service.repo.list_all(limit=1)
        if not registries:
            raise HTTPException(status_code=404, detail="No master registries found. Run /initialize first.")
        registry_id = registries[0].id

    pats = await service.repo.get_patents_by_registry(registry_id)
    pats_mapped = [{
        "id": p.id,
        "registry_id": p.registry_id,
        "title": p.title,
        "status": p.status,
        "claims_tree": p.claims_tree,
        "evidence_package": p.evidence_package,
        "licensing_assets": p.licensing_assets
    } for p in pats]

    return {
        "registry_id": registry_id,
        "patents": pats_mapped
    }


@router.get("/commercialization", response_model=EcosystemCommercializationResponse)
async def get_commercialization_portfolio(
    registry_id: Optional[UUID] = None,
    service: MriipeService = Depends(get_mriipe_service)
):
    """
    GET /ecosystem/commercialization
    Retrieves tech readiness metrics, value propositions, and rollout blueprints.
    """
    if not registry_id:
        registries = await service.repo.list_all(limit=1)
        if not registries:
            raise HTTPException(status_code=404, detail="No master registries found. Run /initialize first.")
        registry_id = registries[0].id

    comm = await service.repo.get_commercializations_by_registry(registry_id)
    comm_mapped = [{
        "id": c.id,
        "registry_id": c.registry_id,
        "technology_readiness_level": c.technology_readiness_level,
        "deployment_plans": c.deployment_plans,
        "business_models": c.business_models,
        "partner_ecosystem": c.partner_ecosystem
    } for c in comm]

    return {
        "registry_id": registry_id,
        "commercialization": comm_mapped
    }


@router.get("/roadmap", response_model=EcosystemRoadmapResponse)
async def get_roadmap_details(
    registry_id: Optional[UUID] = None,
    service: MriipeService = Depends(get_mriipe_service)
):
    """
    GET /ecosystem/roadmap
    Retrieves 1-3-5 year academic and industrial roadmaps.
    """
    if not registry_id:
        registries = await service.repo.list_all(limit=1)
        if not registries:
            raise HTTPException(status_code=404, detail="No master registries found. Run /initialize first.")
        registry_id = registries[0].id

    rd = await service.repo.get_roadmaps_by_registry(registry_id)
    rd_mapped = [{
        "id": r.id,
        "registry_id": r.registry_id,
        "horizon_1_year": r.horizon_1_year,
        "horizon_3_year": r.horizon_3_year,
        "horizon_5_year": r.horizon_5_year,
        "academic_roadmap": r.academic_roadmap,
        "industrial_roadmap": r.industrial_roadmap
    } for r in rd]

    return {
        "registry_id": registry_id,
        "roadmap": rd_mapped
    }


@router.get("/governance", response_model=EcosystemGovernanceResponse)
async def get_governance_details(
    registry_id: Optional[UUID] = None,
    service: MriipeService = Depends(get_mriipe_service)
):
    """
    GET /ecosystem/governance
    Retrieves AI governance policy codes and succession community rules.
    """
    if not registry_id:
        registries = await service.repo.list_all(limit=1)
        if not registries:
            raise HTTPException(status_code=404, detail="No master registries found. Run /initialize first.")
        registry_id = registries[0].id

    gov = service.get_governance_and_sustainability()
    
    return {
        "registry_id": registry_id,
        "governance_policies": gov["governance_policies"],
        "ethics_guidelines": gov["ethics_guidelines"],
        "sustainability_model": gov["sustainability_model"]
    }
