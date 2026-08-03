from uuid import UUID
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.db_session import get_db_session
from app.repositories.trust_repo import TrustRepository
from app.services.trust_service import TrustService

router = APIRouter(prefix="/trust", tags=["TCAP Trust Framework"])

# =========================================================================
# PYDANTIC SCHEMAS
# =========================================================================

class ConsentRequest(BaseModel):
    patient_id: UUID
    consent_type: str # RESEARCH, SHARING, TREATMENT, TELEMEDICINE
    status: str # GRANTED, REVOKED, PENDING
    signature_proof: Optional[str] = None
    ip_address: Optional[str] = None
    expires_in_days: Optional[int] = 365

# =========================================================================
# ENDPOINTS
# =========================================================================

@router.get("/status", status_code=status.HTTP_200_OK)
async def get_trust_status(
    session: AsyncSession = Depends(get_db_session)
):
    """
    GET /trust/status
    Retrieves high-level security status, active policy count, and regulatory readiness rating.
    """
    repo = TrustRepository(session)
    service = TrustService(repo)
    return await service.get_system_status()


@router.get("/compliance", status_code=status.HTTP_200_OK)
async def get_regulatory_compliance(
    session: AsyncSession = Depends(get_db_session)
):
    """
    GET /trust/compliance
    Retrieves mapped compliance assessments for HIPAA, GDPR, ISO 27001, and NIST AI RMF.
    """
    repo = TrustRepository(session)
    service = TrustService(repo)
    return await service.compliance_manager.assess_regulatory_readiness()


@router.get("/audit", status_code=status.HTTP_200_OK)
async def get_audit_trail(
    limit: int = 50,
    offset: int = 0,
    session: AsyncSession = Depends(get_db_session)
):
    """
    GET /trust/audit
    Retrieves logged security, clinical access, and system modification audits.
    """
    repo = TrustRepository(session)
    logs = await repo.get_audit_logs(limit=limit, offset=offset)
    return [
        {
            "audit_id": str(log.id),
            "user_id": str(log.user_id) if log.user_id else None,
            "action": log.action,
            "table_name": log.table_name,
            "row_id": log.row_id,
            "timestamp": log.timestamp.isoformat(),
            "new_values": log.new_values
        }
        for log in logs
    ]


@router.get("/score", status_code=status.HTTP_200_OK)
async def compute_and_fetch_trust_score(
    drift: float = 0.02,
    confidence: float = 0.95,
    missing: float = 0.04,
    adversarial_alerts: int = 0,
    session: AsyncSession = Depends(get_db_session)
):
    """
    GET /trust/score
    Triggers recalculation of the platform's multi-pillar clinical trust index and returns logs.
    """
    repo = TrustRepository(session)
    service = TrustService(repo)
    metrics = await service.score_engine.compute_and_persist_trust_metrics(
        recent_drift_score=drift,
        recent_prediction_confidence=confidence,
        missing_data_pct=missing,
        adversarial_events_count=adversarial_alerts
    )
    return {
        "overall_trust_score": metrics.overall_trust_score,
        "metrics_breakdown": {
            "security": metrics.security_score,
            "privacy": metrics.privacy_score,
            "stability": metrics.stability_score,
            "explainability": metrics.explainability_score,
            "audit": metrics.audit_score,
            "compliance": metrics.compliance_score,
            "quality": metrics.data_quality_score,
            "reliability": metrics.reliability_score
        },
        "computed_at": metrics.computed_at.isoformat()
    }


@router.post("/consent", status_code=status.HTTP_201_CREATED)
async def update_patient_consent(
    data: ConsentRequest,
    session: AsyncSession = Depends(get_db_session)
):
    """
    POST /trust/consent
    Registers or updates patient data sharing consent bounds.
    """
    try:
        repo = TrustRepository(session)
        service = TrustService(repo)
        
        expires_at = None
        if data.expires_in_days:
            expires_at = datetime.now(timezone.utc) + timedelta(days=data.expires_in_days)
            
        record = await service.privacy_engine.repo.save_consent_record(
            patient_id=data.patient_id,
            consent_type=data.consent_type,
            status=data.status,
            signature_proof=data.signature_proof,
            ip_address=data.ip_address,
            expires_at=expires_at
        )

        # Log audit trail event
        await repo.log_custom_audit_event(
            action=f"CONSENT_{data.status.upper()}",
            table_name="trust_consent_records",
            row_id=str(record.id),
            new_values={"consent_type": data.consent_type, "status": data.status}
        )

        return {
            "status": "success",
            "consent_id": str(record.id),
            "patient_id": str(record.patient_id),
            "consent_type": record.consent_type,
            "consent_status": record.status,
            "granted_at": record.granted_at.isoformat()
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Consent registration failed: {str(e)}"
        )


@router.get("/governance", status_code=status.HTTP_200_OK)
async def get_model_governance(
    model_id: Optional[UUID] = None,
    session: AsyncSession = Depends(get_db_session)
):
    """
    GET /trust/governance
    Retrieves full audit trails of AI model lifecycle events (trainings, validation runs).
    """
    repo = TrustRepository(session)
    service = TrustService(repo)
    history = await service.governance_manager.repo.get_governance_history(model_id)
    return [
        {
            "event_id": str(h.id),
            "model_id": str(h.model_id) if h.model_id else None,
            "action": h.action,
            "performed_by": h.performed_by,
            "status": h.status,
            "details": h.details,
            "timestamp": h.timestamp.isoformat()
        }
        for h in history
    ]


@router.get("/model", status_code=status.HTTP_200_OK)
async def get_model_details(
    model_id: UUID,
    session: AsyncSession = Depends(get_db_session)
):
    """
    GET /trust/model
    Retrieves specific approvals, validation ratings, and dataset/feature lineage for an AI model.
    """
    repo = TrustRepository(session)
    service = TrustService(repo)
    
    history = await service.governance_manager.get_model_governance_history(model_id)
    lineage = service.governance_manager.get_dataset_lineage(model_id)
    
    return {
        "model_id": str(model_id),
        "dataset_lineage": lineage,
        "lifecycle_events": history
    }
