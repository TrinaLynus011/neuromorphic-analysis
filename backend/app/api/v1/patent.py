from uuid import UUID
import json
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies.db_session import get_db_session
from app.repositories.patent_repo import PatentRepository
from app.services.patent_service import PatentService
from app.schemas.patent import (
    PatentAnalyzeRequest,
    PatentAnalyzeResponse,
    PatentPortfolioResponse,
    PatentFamilyResponse,
    PatentEvidenceResponse,
    PatentClaimsResponse,
    PatentInnovationResponse,
    PatentReportResponse
)

router = APIRouter(prefix="/patent", tags=["PEIPF Patent Engineering & Intellectual Property Portfolio Framework"])

# Helper to load service
def get_patent_service(session = Depends(get_db_session)) -> PatentService:
    repo = PatentRepository(session)
    return PatentService(repo)


@router.post("/analyze", response_model=PatentAnalyzeResponse, status_code=status.HTTP_201_CREATED)
async def analyze_portfolio(
    data: PatentAnalyzeRequest,
    service: PatentService = Depends(get_patent_service),
    session = Depends(get_db_session)
):
    """
    POST /patent/analyze
    Runs the discovery engine and registers all patent inventions, claims, comparisons, and assets.
    """
    try:
        res = await service.analyze_and_build_portfolio(
            portfolio_id=data.portfolio_id,
            custom_title=data.title,
            custom_inventors=data.inventors,
            filing_strategy=data.filing_strategy
        )
        await session.commit()
        return res
    except Exception as e:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Patent analysis and compilation failed: {str(e)}"
        )


@router.post("/portfolio", response_model=PatentPortfolioResponse, status_code=status.HTTP_201_CREATED)
async def create_portfolio_manually(
    data: PatentAnalyzeRequest,
    service: PatentService = Depends(get_patent_service),
    session = Depends(get_db_session)
):
    """
    POST /patent/portfolio
    Creates a new empty patent portfolio project.
    """
    try:
        p = await service.repo.save_portfolio(
            title=data.title or "Custom Patent Portfolio",
            description="Manually created patent portfolio",
            status="IDENTIFIED",
            inventors=data.inventors or ["Trina Lynus"],
            filing_strategy=data.filing_strategy or "PCT"
        )
        await session.commit()
        return p
    except Exception as e:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Creating portfolio failed: {str(e)}"
        )


@router.get("/families", response_model=PatentFamilyResponse)
async def get_families(
    portfolio_id: Optional[UUID] = None,
    service: PatentService = Depends(get_patent_service)
):
    """
    GET /patent/families
    Retrieves the 9 modular patent families and continuation paths.
    """
    if not portfolio_id:
        portfolios = await service.repo.list_all(limit=1)
        if not portfolios:
            raise HTTPException(status_code=404, detail="No patent portfolios found. Run /analyze first.")
        portfolio_id = portfolios[0].id

    res = service.organize_patent_families(portfolio_id)
    return res


@router.get("/evidence", response_model=List[PatentEvidenceResponse])
async def get_evidence(
    portfolio_id: Optional[UUID] = None,
    service: PatentService = Depends(get_patent_service)
):
    """
    GET /patent/evidence
    Retrieves validation logs, benchmark outcomes, and scientific trial results verifying claim items.
    """
    if not portfolio_id:
        portfolios = await service.repo.list_all(limit=1)
        if not portfolios:
            raise HTTPException(status_code=404, detail="No patent portfolios found. Run /analyze first.")
        portfolio_id = portfolios[0].id

    ev = await service.repo.get_evidence_by_portfolio(portfolio_id)
    return ev


@router.get("/claims", response_model=PatentClaimsResponse)
async def get_claims_list(
    portfolio_id: Optional[UUID] = None,
    service: PatentService = Depends(get_patent_service)
):
    """
    GET /patent/claims
    Retrieves potential independent/dependent claims, dependency trees, and coverage matrices.
    """
    if not portfolio_id:
        portfolios = await service.repo.list_all(limit=1)
        if not portfolios:
            raise HTTPException(status_code=404, detail="No patent portfolios found. Run /analyze first.")
        portfolio_id = portfolios[0].id

    claims = await service.repo.get_claims_by_portfolio(portfolio_id)
    ind = [c for c in claims if c.claim_type == "INDEPENDENT"]
    dep = [c for c in claims if c.claim_type == "DEPENDENT"]
    
    # Format schemas compatible with Pydantic response models
    ind_mapped = [{"claim_number": c.claim_number, "claim_text": c.claim_text, "feature_mapping": c.feature_mapping} for c in ind]
    dep_mapped = [{"claim_number": c.claim_number, "parent_claim_number": c.parent_claim_number, "claim_text": c.claim_text, "feature_mapping": c.feature_mapping} for c in dep]
    
    tree = service.claim_manager.get_claim_dependency_tree()
    matrix = service.claim_manager.get_claim_coverage_matrix()
    boundaries = service.claim_manager.get_innovation_boundaries()

    return {
        "portfolio_id": portfolio_id,
        "independent_claims": ind_mapped,
        "dependent_claims": dep_mapped,
        "claim_dependency_tree": tree,
        "claim_coverage_matrix": matrix,
        "innovation_boundaries": boundaries
    }


@router.get("/innovation", response_model=PatentInnovationResponse)
async def get_innovations_list(
    portfolio_id: Optional[UUID] = None,
    service: PatentService = Depends(get_patent_service)
):
    """
    GET /patent/innovation
    Retrieves discovered novel algorithms, workflows, metrics, and architectures.
    """
    if not portfolio_id:
        portfolios = await service.repo.list_all(limit=1)
        if not portfolios:
            raise HTTPException(status_code=404, detail="No patent portfolios found. Run /analyze first.")
        portfolio_id = portfolios[0].id

    inno = await service.repo.get_innovations_by_portfolio(portfolio_id)
    inno_mapped = [
        {
            "name": i.name,
            "innovation_type": i.innovation_type,
            "technical_description": i.technical_description,
            "novelty_justification": i.novelty_justification,
            "performance_gain": i.performance_gain
        } for i in inno
    ]

    return {
        "portfolio_id": portfolio_id,
        "innovations": inno_mapped,
        "discovered_count": len(inno_mapped)
    }


@router.get("/report", response_model=PatentReportResponse)
async def get_report_package(
    portfolio_id: Optional[UUID] = None,
    service: PatentService = Depends(get_patent_service)
):
    """
    GET /patent/report
    Retrieves the complete Technology Specification and Innovation/Novelty Reports.
    """
    if not portfolio_id:
        portfolios = await service.repo.list_all(limit=1)
        if not portfolios:
            raise HTTPException(status_code=404, detail="No patent portfolios found. Run /analyze first.")
        portfolio_id = portfolios[0].id

    p = await service.repo.get_by_id(portfolio_id)
    if not p:
        raise HTTPException(status_code=404, detail=f"No portfolio found for ID {portfolio_id}")

    spec = service.generate_technical_specifications(portfolio_id)
    draws = service.generate_patent_drawing_specifications()
    
    # Fetch assets
    inventions_data = await service.repo.get_innovations_by_portfolio(portfolio_id)
    claims_data = await service.repo.get_claims_by_portfolio(portfolio_id)
    prior_art_data = await service.repo.get_prior_art_by_portfolio(portfolio_id)
    evidence_data = await service.repo.get_evidence_by_portfolio(portfolio_id)
    comm_data = await service.repo.get_commercialization_asset_by_portfolio(portfolio_id)

    # Build structured reports
    innovation_rep = {
        "title": "Clinical Innovation Discovered Report",
        "innovations_count": len(inventions_data),
        "inventions": [{"name": i.name, "type": i.innovation_type, "description": i.technical_description} for i in inventions_data]
    }
    
    novelty_rep = {
        "title": "Patent Novelty Comparison Report",
        "comparisons": [{"citation": a.citation_reference, "prior_art_system": a.title, "differentiation": a.differentiation} for a in prior_art_data],
        "novelty_boundaries": service.claim_manager.get_innovation_boundaries()
    }

    inventive_step_rep = {
        "title": "Patent Inventive Step Report",
        "technical_improvements": service.prior_art_manager.get_inventive_step_summary()["technical_improvements"],
        "unexpected_advantages": service.prior_art_manager.get_inventive_step_summary()["unexpected_advantages"],
        "technical_synergies": service.prior_art_manager.get_inventive_step_summary()["technical_synergies"],
        "clinical_benefits": service.prior_art_manager.get_inventive_step_summary()["clinical_benefits"]
    }

    evidence_pkg = {
        "title": "Claims Supporting Evidence Package",
        "evidence_links_count": len(evidence_data),
        "linked_evidence": [{"claim": e.claim_reference, "type": e.evidence_type, "reference_id": e.reference_id, "data": e.summary_data} for e in evidence_data]
    }

    comm_sum = {
        "title": "Intellectual Property Commercialization Summary",
        "technology_readiness_level": comm_data.technology_readiness_level if comm_data else 4,
        "licensing_opportunities": comm_data.licensing_opportunities if comm_data else [],
        "value_proposition": comm_data.value_proposition if comm_data else "",
        "competitive_positioning": comm_data.competitive_positioning if comm_data else "",
        "commercial_advantages": comm_data.commercial_advantages if comm_data else []
    }

    return {
        "portfolio_id": portfolio_id,
        "title": p.title,
        "technical_specification_package": spec,
        "innovation_report": innovation_rep,
        "novelty_report": novelty_rep,
        "inventive_step_report": inventive_step_rep,
        "evidence_package": evidence_pkg,
        "commercialization_summary": comm_sum,
        "drawing_specifications": draws
    }
