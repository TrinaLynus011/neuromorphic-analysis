import logging
import time
from uuid import UUID, uuid4
from typing import Dict, Any, Tuple, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.database.models.eaci import (
    EaciInferenceSession,
    EaciExecutionHistory,
    EaciBackendRegistry,
    EaciEnergyMetric,
    EaciLatencyMetric,
    EaciEventPriorityLog
)
from app.repositories.eaci_repository import EaciRepository
from app.services.snn_interface import SnnAdapter
from app.services.inference_router import InferenceRouter

logger = logging.getLogger(__name__)

class AdaptiveEventProcessor:
    """
    Coordinates EACI sessions, routes events, runs simulated model backends,
    and captures energy and execution latency metrics.
    """
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = EaciRepository(session)
        self.router = InferenceRouter()
        self.snn_adapter = SnnAdapter()

    async def get_or_create_session(self, patient_uuid: UUID) -> EaciInferenceSession:
        """Fetches active session or creates a new one for the patient."""
        existing = await self.repo.get_by_patient_id(patient_uuid)
        if existing:
            return existing

        eaci_session = EaciInferenceSession(
            id=uuid4(),
            patient_id=patient_uuid,
            status="ACTIVE"
        )
        await self.repo.save(eaci_session)
        logger.info(f"Initialized active EACI Inference Session: {eaci_session.id}")
        return eaci_session

    async def process_event_inference(
        self,
        patient_uuid: UUID,
        event_type: str,
        payload: Dict[str, Any],
        max_latency_ms: Optional[float] = None,
        max_energy_microjoules: Optional[float] = None
    ) -> Tuple[EaciExecutionHistory, EaciEnergyMetric, EaciLatencyMetric]:
        """
        Coordinates routing selection, executes backend model evaluation,
        and saves complete latency/energy profile records.
        """
        start_routing = time.perf_counter()
        
        # 1. Resolve Session
        eaci_session = await self.get_or_create_session(patient_uuid)

        # 2. Dynamic Routing Selection
        selected_backend = self.router.select_backend(
            event_type, 
            payload, 
            max_latency_ms, 
            max_energy_microjoules
        )
        end_routing = time.perf_counter()
        routing_time_ms = (end_routing - start_routing) * 1000

        # Log prioritization
        severity, urgency = self.router.prioritize_event(event_type, payload)
        pri_log = EaciEventPriorityLog(
            id=uuid4(),
            event_type=event_type,
            raw_severity=severity,
            calculated_priority=severity * 1.2,
            reason=f"Event prioritize rank calculated. Urgent: {urgency}."
        )
        await self.repo.save_priority_log(pri_log)

        # 3. Simulate Model Inferences
        start_exec = time.perf_counter()
        
        # Simulated parameters
        prediction_output = {"class": "stable", "readmission_risk": 0.12}
        confidence = 0.95
        est_cpu_w = 0.5
        est_snn_w = 0.0

        if selected_backend == "SNN":
            # Extract arbitrary numeric values from payload
            numeric_vals = [float(v) for v in payload.values() if isinstance(v, (int, float))]
            if not numeric_vals:
                numeric_vals = [72.0] # default baseline
            risk = self.snn_adapter.run_inference_on_hardware(numeric_vals)
            prediction_output = {"class": "elevated" if risk > 0.4 else "stable", "readmission_risk": risk}
            confidence = 0.88
            latency_ms = 1.8
            energy_uj = 8.5
            est_snn_w = 0.005 # very low neuromorphic power

        elif selected_backend == "TRANSFORMER":
            prediction_output = {"class": "critical", "readmission_risk": 0.78}
            confidence = 0.98
            latency_ms = 18.5
            energy_uj = 195.0
            est_cpu_w = 2.5

        elif selected_backend == "LSTM":
            prediction_output = {"class": "elevated", "readmission_risk": 0.35}
            confidence = 0.92
            latency_ms = 7.2
            energy_uj = 48.0
            est_cpu_w = 1.2

        else: # CLASSICAL_ML
            prediction_output = {"class": "stable", "readmission_risk": 0.18}
            confidence = 0.89
            latency_ms = 3.5
            energy_uj = 22.0
            est_cpu_w = 0.8

        end_exec = time.perf_counter()
        actual_exec_ms = (end_exec - start_exec) * 1000
        total_latency_ms = routing_time_ms + actual_exec_ms

        # 4. Save Execution metrics
        exec_hist = EaciExecutionHistory(
            id=uuid4(),
            session_id=eaci_session.id,
            event_type=event_type,
            selected_backend=selected_backend,
            latency_ms=round(total_latency_ms, 3),
            energy_microjoules=energy_uj,
            prediction_output=prediction_output,
            confidence=confidence
        )
        await self.repo.save_execution(exec_hist)

        # Save Energy footprint logs
        energy_metric = EaciEnergyMetric(
            id=uuid4(),
            session_id=eaci_session.id,
            estimated_cpu_watts=est_cpu_w,
            estimated_neuromorphic_watts=est_snn_w,
            total_energy_microjoules=energy_uj
        )
        await self.repo.save_energy_metric(energy_metric)

        # Save Latency benchmarks
        latency_metric = EaciLatencyMetric(
            id=uuid4(),
            session_id=eaci_session.id,
            routing_time_ms=round(routing_time_ms, 3),
            execution_time_ms=round(actual_exec_ms, 3),
            total_latency_ms=round(total_latency_ms, 3)
        )
        await self.repo.save_latency_metric(latency_metric)

        # Build dynamic backend status updates
        existing_backend = await self.repo.get_backend_by_name(selected_backend)
        if not existing_backend:
            new_reg = EaciBackendRegistry(
                id=uuid4(),
                backend_name=selected_backend,
                is_available=True,
                avg_latency_ms=latency_ms,
                avg_energy_microjoules=energy_uj,
                accuracy_rating=confidence
            )
            await self.repo.save_backend(new_reg)
        else:
            # Running averages
            existing_backend.avg_latency_ms = round((existing_backend.avg_latency_ms + latency_ms) / 2.0, 3)
            existing_backend.avg_energy_microjoules = round((existing_backend.avg_energy_microjoules + energy_uj) / 2.0, 3)
            await self.repo.save_backend(existing_backend)

        logger.info(
            f"Adaptive inference run complete on EACI. Chosen: {selected_backend} "
            f"in {total_latency_ms:.2f}ms. Energy spent: {energy_uj:.1f}uJ."
        )
        return exec_hist, energy_metric, latency_metric
