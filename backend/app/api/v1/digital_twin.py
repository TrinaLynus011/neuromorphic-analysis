import logging
from typing import List, Dict, Any
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.db_session import get_db_session
from app.dependencies.auth_deps import require_permissions
from app.database.models.auth import User
from app.schemas.digital_twin import (
    DigitalTwinResponse,
    DigitalTwinCreate,
    TwinStateResponse,
    TwinSyncRequest,
    TwinSyncResponse,
    TwinSimulationRequest,
    TwinSimulationResponse,
    TwinTrajectoryResponse,
    TwinHistoryResponse,
    TwinCompareResponse
)
from app.services.digital_twin_service import DigitalTwinService
from app.services.twin_synchronization import TwinSynchronizationEngine
from app.services.twin_simulation import TwinSimulationEngine
from app.services.twin_forecasting import TwinForecastingEngine
from app.exceptions.clinical_exceptions import PatientNotFoundError

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/digital-twin", tags=["Clinical Digital Twin"])

@router.post("/create", response_model=DigitalTwinResponse, status_code=status.HTTP_201_CREATED)
async def create_digital_twin(
    payload: DigitalTwinCreate,
    current_user: User = Depends(require_permissions(["run_pipelines"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Initializes a clinical digital twin registration profile for a patient."""
    try:
        service = DigitalTwinService(session)
        twin = await service.create_twin(payload.patient_id)
        return twin
    except PatientNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
    except Exception as e:
        logger.error(f"Error creating digital twin: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/{patient_id}", response_model=DigitalTwinResponse)
async def get_digital_twin(
    patient_id: UUID,
    current_user: User = Depends(require_permissions(["read_patients"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Retrieves active digital twin registry details."""
    service = DigitalTwinService(session)
    twin = await service.get_twin(patient_id)
    if not twin:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Digital twin not initialized for patient: {patient_id}")
    return twin


@router.post("/synchronize", response_model=TwinSyncResponse)
async def synchronize_digital_twin(
    payload: TwinSyncRequest,
    current_user: User = Depends(require_permissions(["run_pipelines"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Triggers an on-demand synchronization cycle for a patient's digital twin."""
    try:
        engine = TwinSynchronizationEngine(session)
        state, log = await engine.synchronize(payload.patient_id)
        return TwinSyncResponse(
            sync_status=log.sync_status,
            latency_ms=log.latency_ms,
            message=log.message
        )
    except Exception as e:
        logger.error(f"Synchronization failed: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.post("/simulate", response_model=TwinSimulationResponse)
async def simulate_twin_intervention(
    payload: TwinSimulationRequest,
    current_user: User = Depends(require_permissions(["run_pipelines"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Simulates a hypothetical clinical intervention and returns estimated outcomes."""
    try:
        # Pre-sync to make sure we simulate on latest values
        sync_engine = TwinSynchronizationEngine(session)
        await sync_engine.synchronize(payload.patient_id)

        engine = TwinSimulationEngine(session)
        sim = await engine.simulate_intervention(
            payload.patient_id,
            payload.intervention_type,
            payload.simulated_improvements
        )
        return TwinSimulationResponse(
            twin_id=sim.twin_id,
            intervention_type=sim.intervention_type,
            baseline_risk=sim.baseline_risk,
            simulated_risk=sim.simulated_risk,
            risk_reduction=sim.risk_reduction,
            outcome_probability=sim.outcome_probability,
            expected_timeline_days=30
        )
    except Exception as e:
        logger.error(f"Simulation failed: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/trajectory/{patient_id}", response_model=TwinTrajectoryResponse)
async def get_twin_trajectory_forecast(
    patient_id: UUID,
    horizon_days: int = 30,
    current_user: User = Depends(require_permissions(["read_patients"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Projects patient risk evolution trajectory over a forecasted time horizon."""
    try:
        # Pre-sync to base forecast on latest wearables
        sync_engine = TwinSynchronizationEngine(session)
        await sync_engine.synchronize(patient_id)

        engine = TwinForecastingEngine(session)
        forecast = await engine.generate_forecast(patient_id, horizon_days)
        return TwinTrajectoryResponse(
            patient_id=patient_id,
            horizon_days=horizon_days,
            trajectory=forecast.forecasted_trajectory,
            confidence_lower=forecast.confidence_lower,
            confidence_upper=forecast.confidence_upper
        )
    except Exception as e:
        logger.error(f"Forecasting failed: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/history/{patient_id}", response_model=TwinHistoryResponse)
async def get_twin_history_logs(
    patient_id: UUID,
    limit: int = 50,
    current_user: User = Depends(require_permissions(["read_patients"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Retrieves chronological state variables for auditing or charts."""
    service = DigitalTwinService(session)
    twin = await service.get_twin(patient_id)
    if not twin:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Digital twin not found.")
    
    history_records = await service.repo.get_history(twin.id, limit=limit)
    history_vars = [h.state_variables for h in history_records]
    return TwinHistoryResponse(patient_id=patient_id, history=history_vars)


@router.get("/state/{patient_id}", response_model=TwinStateResponse)
async def get_twin_active_state(
    patient_id: UUID,
    current_user: User = Depends(require_permissions(["read_patients"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Retrieves the latest synchronized physiological vector state variables."""
    service = DigitalTwinService(session)
    state = await service.get_active_state(patient_id)
    if not state:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No active state variables synchronized.")
    return state


@router.get("/compare", response_model=TwinCompareResponse)
async def compare_cohort_twins(
    patient_id_a: UUID,
    patient_id_b: UUID,
    current_user: User = Depends(require_permissions(["read_patients"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Performs state comparisons between two active patient twins."""
    try:
        service = DigitalTwinService(session)
        comparison = await service.compare_twins(patient_id_a, patient_id_b)
        return comparison
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/replay", response_model=List[Dict[str, Any]])
async def replay_twin_history(
    patient_id: UUID,
    limit: int = 50,
    current_user: User = Depends(require_permissions(["read_patients"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Replays chronological historical state intervals."""
    service = DigitalTwinService(session)
    return await service.get_history_replay(patient_id, limit=limit)
