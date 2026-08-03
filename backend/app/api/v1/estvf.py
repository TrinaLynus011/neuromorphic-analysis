from uuid import UUID
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.db_session import get_db_session
from app.repositories.estvf_repo import EstvfRepository
from app.services.estvf_service import EstvfService

router = APIRouter(prefix="/explainability", tags=["ESTVF Explainability Science"])

# =========================================================================
# PYDANTIC SCHEMAS
# =========================================================================

class ValidateExplanationRequest(BaseModel):
    prediction_id: str

class ClinicianFeedbackRequest(BaseModel):
    explanation_id: UUID
    clinician_id: str
    rating: float
    decision_confidence: float
    cognitive_load: float
    reading_time: float
    feedback_text: Optional[str] = None

# =========================================================================
# ENDPOINTS
# =========================================================================

@router.post("/validate", status_code=status.HTTP_201_CREATED)
async def validate_model_explanation(
    data: ValidateExplanationRequest,
    session: AsyncSession = Depends(get_db_session)
):
    """
    POST /explainability/validate
    Triggers complete mathematical and physiological consistency checks on registered SHAP values.
    """
    try:
        repo = EstvfRepository(session)
        service = EstvfService(repo)
        
        res = await service.validate_explanation(data.prediction_id)
        await session.commit()
        return res
    except ValueError as e:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Explanation validation failed: {str(e)}"
        )


@router.get("/trust", status_code=status.HTTP_200_OK)
async def get_trust_analytics(
    session: AsyncSession = Depends(get_db_session)
):
    """
    GET /explainability/trust
    Retrieves composite clinician, patient, and recommendation trust index scores.
    """
    repo = EstvfRepository(session)
    service = EstvfService(repo)
    return await service.get_compiled_trust_dashboard()


@router.get("/quality", status_code=status.HTTP_200_OK)
async def get_explanation_quality(
    prediction_id: str,
    session: AsyncSession = Depends(get_db_session)
):
    """
    GET /explainability/quality
    Computes mathematical completeness, simplicity entropy, and perturbation fidelity.
    """
    repo = EstvfRepository(session)
    explanation = await repo.get_explanation_by_prediction(prediction_id)
    if not explanation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No explanation registered for this prediction."
        )

    service = EstvfService(repo)
    quality = service.science.evaluate_explanation_quality(explanation.explanation_data, prediction_score=0.85)

    return {
        "explanation_id": str(explanation.id),
        "prediction_id": prediction_id,
        "completeness_score": quality["completeness"],
        "simplicity_score": quality["simplicity"],
        "fidelity_score": quality["fidelity"],
        "uncertainty_rate": quality["uncertainty_rate"]
    }


@router.post("/feedback", status_code=status.HTTP_201_CREATED)
async def submit_clinician_survey(
    data: ClinicianFeedbackRequest,
    session: AsyncSession = Depends(get_db_session)
):
    """
    POST /explainability/feedback
    Records clinician rating, decision confidence, cognitive load score, and reading time.
    """
    try:
        repo = EstvfRepository(session)
        service = EstvfService(repo)
        
        feedback = await service.log_clinician_feedback(
            explanation_id=data.explanation_id,
            clinician_id=data.clinician_id,
            rating=data.rating,
            confidence=data.decision_confidence,
            cognitive_load=data.cognitive_load,
            reading_time=data.reading_time,
            feedback_text=data.feedback_text
        )
        await session.commit()
        
        return {
            "status": "success",
            "feedback_id": str(feedback.id),
            "explanation_id": str(feedback.explanation_id),
            "rating": feedback.rating,
            "decision_confidence": feedback.decision_confidence,
            "cognitive_load_score": feedback.cognitive_load_score
        }
    except Exception as e:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Clinician feedback submission failed: {str(e)}"
        )


@router.get("/report", status_code=status.HTTP_200_OK)
async def get_explainability_report(
    prediction_id: str,
    session: AsyncSession = Depends(get_db_session)
):
    """
    GET /explainability/report
    Generates compiled Markdown text and metrics summaries representing clinical safety audits.
    """
    repo = EstvfRepository(session)
    explanation = await repo.get_explanation_by_prediction(prediction_id)
    if not explanation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No explanation registered for this prediction."
        )

    service = EstvfService(repo)
    val_res = await service.validate_explanation(prediction_id)

    report_lines = [
        f"=======================================================",
        f"EXPLAINABILITY SCIENCE & TRUST VALIDATION REPORT",
        f"=======================================================",
        f"Prediction ID Reference: {prediction_id}",
        f"Audit Date: {datetime.now(timezone.utc).date()}",
        "",
        "1. MATHEMATICAL QUALITY METRICS",
        f"- Completeness: {val_res['quality_metrics']['completeness']:.3f} (Attribution matches output variance)",
        f"- Simplicity Index: {val_res['quality_metrics']['simplicity']:.3f} (Low feature entropy)",
        f"- Local Perturbation Fidelity: {val_res['quality_metrics']['fidelity']:.3f}",
        "",
        "2. SEMANTIC RELATIONSHIPS & KNOWLEDGE GRAPH ALIGNMENT",
        f"- Clinical Ontology Consistency: {val_res['kg_alignment']['semantic_consistency_score']:.3f} (Reasoning paths match)",
        f"- Verified CKG reasoning chains count: {val_res['kg_alignment']['reasoning_chains_verified']}",
        "",
        "3. DIGITAL TWIN SIMULATION CONSISTENCY",
        f"- Trajectory Alignment Index: {val_res['twin_alignment']['trajectory_alignment_score']:.3f}",
        f"- Synchronization Alignment status: {val_res['twin_alignment']['status']}",
        "",
        "4. REGULATORY TRANSPARENCY & AUDITABILITY",
        f"- Feature temporal stability rating: {val_res['temporal_stability']['stability']:.3f}",
        f"- Total composite trust validation index: {val_res['composite_trust_score']:.2f} / 100.0"
    ]

    return {
        "report_summary": "\n".join(report_lines),
        "validation_details": val_res
    }


@router.get("/science", status_code=status.HTTP_200_OK)
async def get_version_controlled_explanations(
    prediction_id: str,
    session: AsyncSession = Depends(get_db_session)
):
    """
    GET /explainability/science
    Retrieves version-controlled raw attribution data and feature lists.
    """
    repo = EstvfRepository(session)
    explanation = await repo.get_explanation_by_prediction(prediction_id)
    if not explanation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No explanation registered for this prediction."
        )

    return {
        "explanation_id": str(explanation.id),
        "prediction_id": prediction_id,
        "method": explanation.explanation_method,
        "version": explanation.version,
        "feature_attributions": explanation.explanation_data
    }
