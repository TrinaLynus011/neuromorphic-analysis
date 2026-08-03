import pytest
from uuid import uuid4
from datetime import datetime

from app.database.models.clinical import Patient
from app.database.models.eaci import (
    EaciInferenceSession,
    EaciExecutionHistory,
    EaciBackendRegistry,
    EaciEnergyMetric,
    EaciLatencyMetric
)
from app.services.snn_interface import SpikeEncoder, SpikeDecoder, SnnAdapter
from app.services.inference_router import InferenceRouter
from app.services.adaptive_event_processor import AdaptiveEventProcessor

def test_spike_encoding_decoding():
    encoder = SpikeEncoder(time_steps=20)
    decoder = SpikeDecoder()

    # Rate encode high value (140 out of [0, 150]) -> high spike density
    spikes_high = encoder.encode_rate(140.0, min_val=0.0, max_val=150.0)
    assert len(spikes_high) == 20
    assert all(s in (0, 1) for s in spikes_high)

    rate_high = decoder.decode_rate(spikes_high)
    # Frequency should be high (e.g. > 0.6)
    assert rate_high > 0.5

    # Rate encode low value -> low spike density
    spikes_low = encoder.encode_rate(10.0, min_val=0.0, max_val=150.0)
    rate_low = decoder.decode_rate(spikes_low)
    assert rate_low < 0.4


def test_event_prioritization():
    router = InferenceRouter()

    # Tachycardia -> HIGH severity
    severity_high, urgency_high = router.prioritize_event("VITALS_HR", {"heart_rate": 130.0})
    assert severity_high == 0.9
    assert urgency_high == "HIGH"

    # Normal heart rate -> LOW severity
    severity_low, urgency_low = router.prioritize_event("VITALS_HR", {"heart_rate": 75.0})
    assert severity_low == 0.2
    assert urgency_low == "LOW"


def test_inference_routing_rules():
    router = InferenceRouter()

    payload = {"heart_rate": 75.0}

    # 1. Energy Constraint (max_energy_microjoules < 45) -> SNN
    backend = router.select_backend("VITALS_HR", payload, max_energy_microjoules=30.0)
    assert backend == "SNN"

    # 2. Latency Constraint (max_latency_ms < 5) -> CLASSICAL_ML
    backend = router.select_backend("VITALS_HR", payload, max_latency_ms=4.0)
    assert backend == "CLASSICAL_ML"

    # 3. Critical Urgency -> TRANSFORMER
    payload_crit = {"heart_rate": 135.0}
    backend = router.select_backend("VITALS_HR", payload_crit)
    assert backend == "TRANSFORMER"


@pytest.mark.asyncio
async def test_adaptive_event_processor_runs(db_session):
    # Setup Patient
    pat_id = uuid4()
    patient = Patient(
        id=pat_id,
        patient_id="PT-EACI-TEST",
        name="Martha Jones",
        age=33,
        gender="Female",
        date_of_birth=datetime(1993, 5, 5).date()
    )
    db_session.add(patient)
    await db_session.flush()

    processor = AdaptiveEventProcessor(db_session)

    # Ingest event with low energy constraint -> routes to SNN
    exec_hist, energy, latency = await processor.process_event_inference(
        pat_id,
        "VITALS_HR",
        {"heart_rate": 88.0},
        max_energy_microjoules=35.0
    )

    assert exec_hist.selected_backend == "SNN"
    assert exec_hist.latency_ms > 0.0
    assert exec_hist.energy_microjoules == 8.5
    assert "readmission_risk" in exec_hist.prediction_output

    # Check metrics DB persistence
    history = await processor.repo.get_execution_history(exec_hist.session_id)
    assert len(history) == 1
    assert history[0].selected_backend == "SNN"

    total_energy = await processor.repo.get_accumulated_energy(exec_hist.session_id)
    assert total_energy == 8.5
