import logging
from typing import List, Dict, Any
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.dependencies.db_session import get_db_session
from app.dependencies.auth_deps import require_permissions
from app.database.models.auth import User
from app.database.models.eaci import EaciExecutionHistory
from app.schemas.eaci import (
    EaciInferRequest,
    EaciInferResponse,
    EaciEventStreamRequest,
    EaciEventStreamResponse,
    EaciBackendStatusResponse,
    EaciExecutionStatsResponse
)
from app.services.adaptive_event_processor import AdaptiveEventProcessor

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/eaci", tags=["Event-Based Adaptive Clinical Intelligence (EACI)"])

@router.post("/infer", response_model=EaciInferResponse)
async def trigger_adaptive_inference(
    payload: EaciInferRequest,
    current_user: User = Depends(require_permissions(["run_pipelines"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Dynamically routes and runs adaptive inference on clinical event telemetry."""
    try:
        processor = AdaptiveEventProcessor(session)
        exec_hist, energy, latency = await processor.process_event_inference(
            payload.patient_id,
            payload.event_type,
            payload.payload,
            payload.max_latency_ms,
            payload.max_energy_microjoules
        )
        return EaciInferResponse(
            session_id=exec_hist.session_id,
            selected_backend=exec_hist.selected_backend,
            prediction=exec_hist.prediction_output,
            confidence=exec_hist.confidence,
            latency_ms=exec_hist.latency_ms,
            energy_microjoules=exec_hist.energy_microjoules
        )
    except Exception as e:
        logger.error(f"Inference routing execution failed: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.post("/events", response_model=EaciEventStreamResponse)
async def ingest_clinical_events_stream(
    payload: EaciEventStreamRequest,
    current_user: User = Depends(require_permissions(["run_pipelines"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Processes an incoming stream of clinical events using adaptive backends."""
    try:
        processor = AdaptiveEventProcessor(session)
        backends_selected = []
        total_latency = 0.0
        total_energy = 0.0
        
        for ev in payload.events:
            exec_hist, energy, latency = await processor.process_event_inference(
                payload.patient_id,
                ev.event_type,
                ev.payload
            )
            backends_selected.append(exec_hist.selected_backend)
            total_latency += exec_hist.latency_ms
            total_energy += exec_hist.energy_microjoules

        avg_lat = total_latency / len(payload.events) if payload.events else 0.0

        return EaciEventStreamResponse(
            patient_id=payload.patient_id,
            processed_count=len(payload.events),
            selected_backends=backends_selected,
            avg_latency_ms=round(avg_lat, 3),
            total_energy_microjoules=round(total_energy, 3)
        )
    except Exception as e:
        logger.error(f"Event stream processing failed: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/backends", response_model=List[EaciBackendStatusResponse])
async def list_available_backends(
    current_user: User = Depends(require_permissions(["read_patients"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Lists registered adaptive execution backends and performance telemetry statistics."""
    processor = AdaptiveEventProcessor(session)
    backends = await processor.repo.get_backends()
    return backends


@router.get("/history")
async def get_execution_history_logs(
    patient_id: UUID,
    limit: int = 50,
    current_user: User = Depends(require_permissions(["read_patients"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Retrieves routing history logs for a patient session."""
    processor = AdaptiveEventProcessor(session)
    eaci_session = await processor.repo.get_by_patient_id(patient_id)
    if not eaci_session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No active EACI session found.")
    
    history = await processor.repo.get_execution_history(eaci_session.id, limit=limit)
    return [
        {
            "id": h.id,
            "event_type": h.event_type,
            "selected_backend": h.selected_backend,
            "latency_ms": h.latency_ms,
            "energy_microjoules": h.energy_microjoules,
            "prediction": h.prediction_output,
            "created_at": h.created_at.isoformat()
        }
        for h in history
    ]


@router.get("/metrics", response_model=EaciExecutionStatsResponse)
async def get_accumulated_telemetry_metrics(
    patient_id: UUID,
    current_user: User = Depends(require_permissions(["read_patients"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Aggregates latency profiles and total energy consumption benchmarks."""
    processor = AdaptiveEventProcessor(session)
    eaci_session = await processor.repo.get_by_patient_id(patient_id)
    if not eaci_session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Inference session not found.")

    energy_spent = await processor.repo.get_accumulated_energy(eaci_session.id)
    avg_latency = await processor.repo.get_avg_latency(eaci_session.id)

    # Calculate distributions
    query = select(EaciExecutionHistory.selected_backend).filter(EaciExecutionHistory.session_id == eaci_session.id)
    res = await session.execute(query)
    backends = res.scalars().all()
    
    distribution = {}
    for b in backends:
        distribution[b] = distribution.get(b, 0) + 1

    return EaciExecutionStatsResponse(
        total_inferences=len(backends),
        backend_distribution=distribution,
        total_energy_microjoules=energy_spent,
        avg_latency_ms=avg_latency
    )


@router.get("/execution")
async def get_execution_scheduler_logs(
    limit: int = 50,
    current_user: User = Depends(require_permissions(["read_patients"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Retrieves real-time scheduling priority and prioritization logs."""
    from app.database.models.eaci import EaciEventPriorityLog
    query = select(EaciEventPriorityLog).order_by(EaciEventPriorityLog.created_at.desc()).limit(limit)
    res = await session.execute(query)
    logs = res.scalars().all()
    return [
        {
            "event_type": l.event_type,
            "severity": l.raw_severity,
            "priority": l.calculated_priority,
            "reason": l.reason,
            "timestamp": l.created_at.isoformat()
        }
        for l in logs
    ]
