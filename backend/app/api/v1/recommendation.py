from uuid import UUID
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.db_session import get_db_session
from app.dependencies.auth_deps import require_permissions
from app.database.models.auth import User
from app.schemas.recommendation import (
    RecommendationResponse,
    RecommendationReviewRequest,
    RecommendationSimulationRequest,
    RecommendationSimulationResponse,
    RecommendationHistoryResponse
)
from app.services.clinical_decision_service import ClinicalDecisionService
from app.services.intervention_simulator import InterventionSimulator
from app.services.recommendation_version_manager import RecommendationVersionManager

router = APIRouter(prefix="/recommendations", tags=["Interventions Recommendations"])

@router.post("/generate", response_model=RecommendationResponse, status_code=status.HTTP_201_CREATED)
async def generate_recommendation(
    patient_id: UUID,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_permissions(["write_patient"]))
):
    """
    Evaluate rules on patient's current state and generate prioritized recommendations.
    """
    service = ClinicalDecisionService(db)
    try:
        recommendation = await service.generate_recommendations(patient_id)
        if not recommendation:
            raise HTTPException(status_code=404, detail="No recommendation triggers activated for patient.")
        return recommendation
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/patient/{patient_id}", response_model=List[RecommendationResponse])
async def get_patient_recommendations(
    patient_id: UUID,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_permissions(["read_patient"]))
):
    """
    Get active recommendations for a given patient.
    """
    service = ClinicalDecisionService(db)
    return await service.get_patient_recommendations(patient_id)

@router.get("/history/{patient_id}", response_model=List[RecommendationResponse])
async def get_patient_history(
    patient_id: UUID,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_permissions(["read_patient"]))
):
    """
    Get all historical recommendations for a patient.
    """
    service = ClinicalDecisionService(db)
    return await service.get_patient_history(patient_id)

@router.post("/review", response_model=RecommendationResponse)
async def review_recommendation(
    payload: RecommendationReviewRequest,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_permissions(["write_patient"]))
):
    """
    Clinician workflow endpoint to approve, reject, modify, or complete a recommendation.
    """
    service = ClinicalDecisionService(db)
    try:
        modified_actions_list = None
        if payload.modified_actions:
            modified_actions_list = [act.dict() for act in payload.modified_actions]
            
        return await service.process_recommendation_review(
            recommendation_id=payload.recommendation_id,
            status=payload.status,
            clinical_notes=payload.clinical_notes,
            modified_actions=modified_actions_list
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.post("/simulate", response_model=RecommendationSimulationResponse)
async def simulate_recommendation_outcome(
    payload: RecommendationSimulationRequest,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_permissions(["read_patient"]))
):
    """
    Simulate the clinical outcomes of executing recommendations.
    """
    simulator = InterventionSimulator(db)
    try:
        return await simulator.simulate_intervention(
            patient_id=payload.patient_id,
            simulated_improvements=payload.simulated_improvements
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/outcomes/{patient_id}", response_model=List[RecommendationHistoryResponse])
async def get_patient_outcomes(
    patient_id: UUID,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_permissions(["read_patient"]))
):
    """
    Retrieve clinical outcome history for patient interventions.
    """
    service = ClinicalDecisionService(db)
    return await service.get_patient_outcomes(patient_id)

@router.get("/version/{id}", response_model=Dict[str, str])
async def get_recommendation_versions(
    id: str,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_permissions(["read_patient"]))
):
    """
    Get version details mapping recommendation version, prediction version, explanation version, and rule version.
    """
    version_manager = RecommendationVersionManager(db)
    if id == "active":
        return await version_manager.get_active_system_versions()
    
    try:
        rec_id = UUID(id)
        from app.database.models.recommendation import RecommendationHistory
        from sqlalchemy.future import select
        query = select(RecommendationHistory).filter(RecommendationHistory.recommendation_id == rec_id).limit(1)
        res = await db.execute(query)
        hist = res.scalars().first()
        if not hist:
            return await version_manager.get_active_system_versions()
        return {
            "recommendation_version": hist.recommendation_version,
            "prediction_version": hist.prediction_version or "1.0.0",
            "explanation_version": hist.explanation_version or "1.0.0",
            "rule_version": hist.rule_version or "1.0.0"
        }
    except Exception:
        return await version_manager.get_active_system_versions()
