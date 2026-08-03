import pytest
from uuid import uuid4
from datetime import datetime, timezone

from app.database.models.clinical import Patient
from app.database.models.edge import EdgeDevice, EdgeSession, OfflineEvent
from app.repositories.edge_repo import EdgeRepository
from app.services.edge_security import EdgeSecurityService
from app.services.edge_energy import EdgeEnergyService
from app.services.edge_twin import EdgeTwinService
from app.services.edge_event_processor import EdgeEventProcessor
from app.services.edge_sync import EdgeSyncService
from app.services.edge_runtime import EdgeRuntimeService
from app.services.edge_tinyml import TinyMLRegistry

def test_tinyml_framework_execution():
    # 1. Test TFLite
    tflite = TinyMLRegistry.get_interface("tflite")
    tflite.load_model("clinical_readmission_v2.tflite")
    res_tf = tflite.run_inference({"heart_rate": 105.0, "oxygen_saturation": 91.0})
    assert res_tf["risk_score"] > 0.5
    assert res_tf["framework"] == "TensorFlow Lite"

    # 2. Test ONNX
    onnx = TinyMLRegistry.get_interface("onnx")
    onnx.load_model("model.onnx")
    res_onnx = onnx.run_inference({"heart_rate": 70.0, "systolic_bp": 150.0})
    assert res_onnx["risk_score"] > 0.2
    assert res_onnx["framework"] == "ONNX Runtime"

    # 3. Test OpenVINO
    openvino = TinyMLRegistry.get_interface("openvino")
    openvino.load_model("model.xml")
    res_vino = openvino.run_inference({"heart_rate": 108.0})
    assert res_vino["risk_score"] > 0.4
    assert res_vino["framework"] == "OpenVINO"


def test_energy_metrics_and_power_modes():
    repo = None # Mock not required for unit logic
    energy_svc = EdgeEnergyService(repo)

    # Test cost estimation
    tflite_cost = energy_svc.calculate_inference_cost("tflite", 2.0)
    assert tflite_cost == 160.0 # 80 mW * 2 ms

    wifi_tx_cost = energy_svc.calculate_transmission_cost(1000, "WIFI") # 1000 bytes
    assert wifi_tx_cost > 0.0

    # Test Power Modes
    mode_normal = energy_svc.determine_power_mode(85.0, 36.0)
    assert mode_normal == "NORMAL"

    mode_saving = energy_svc.determine_power_mode(30.0, 38.0)
    assert mode_saving == "POWER_SAVING"

    mode_suspend = energy_svc.determine_power_mode(12.0, 47.0)
    assert mode_suspend == "CRITICAL_SUSPEND"


def test_edge_twin_caching_and_drift():
    repo = None
    twin_svc = EdgeTwinService(repo)

    pat_id = uuid4()
    # Test caching
    twin_svc.update_local_cache(pat_id, {"heart_rate": 78.0, "spo2": 97.0})
    cache = twin_svc.get_local_cache(pat_id)
    assert cache is not None
    assert cache["heart_rate"] == 78.0

    # Test drift calculation
    local_state = {"heart_rate": 80.0, "spo2": 95.0}
    cloud_state = {"heart_rate": 80.0, "spo2": 95.0}
    drift_aligned = twin_svc.calculate_drift(local_state, cloud_state)
    assert drift_aligned == 0.0

    cloud_state_drifted = {"heart_rate": 120.0, "spo2": 90.0}
    drift_high = twin_svc.calculate_drift(local_state, cloud_state_drifted)
    assert drift_high > 0.0


def test_edge_event_processing():
    proc = EdgeEventProcessor()

    # Vitals check
    sev, msg = proc.process_vital_reading("heart_rate", 125.0)
    assert sev == "CRITICAL"
    assert "Critical heart rate" in msg

    # Missed medication
    sev_med, msg_med = proc.process_medication_event("Beta-Blocker", "MISSED")
    assert sev_med == "HIGH"

    # Emergency Detection
    is_emergency, msg_em = proc.detect_emergencies({"fall_detected": True})
    assert is_emergency is True
    assert "fall detected" in msg_em

    # Sensor failure
    is_fail, msg_fail = proc.detect_sensor_failure({"lead_off": True})
    assert is_fail is True


def test_sync_conflict_resolution():
    repo = None
    sync_svc = EdgeSyncService(repo)

    # 1. Severity Resolution
    edge_ev = {"id": "1", "severity": "HIGH", "payload": {"val": 10}, "local_timestamp": "2026-07-17T09:00:00Z"}
    target_ev = {"id": "1", "severity": "CRITICAL", "payload": {"val": 20}, "local_timestamp": "2026-07-17T09:05:00Z"}

    resolved = sync_svc.resolve_clinical_priority(edge_ev, target_ev)
    assert resolved["id"] == "1"
    assert resolved["severity"] == "CRITICAL" # Critical overrides High

    # 2. Timestamp Resolution
    edge_ev_same = {"id": "2", "severity": "HIGH", "payload": {"val": 10}, "local_timestamp": "2026-07-17T09:00:00Z"}
    target_ev_same = {"id": "2", "severity": "HIGH", "payload": {"val": 20}, "local_timestamp": "2026-07-17T09:05:00Z"}

    resolved_time = sync_svc.resolve_clinical_priority(edge_ev_same, target_ev_same)
    assert resolved_time["payload"]["val"] == 20 # Last-Write-Wins overrides


@pytest.mark.asyncio
async def test_edge_runtime_inference_and_telemetry(db_session):
    # Setup patient
    pat_id = uuid4()
    patient = Patient(
        id=pat_id,
        patient_id="PT-EDGE-UNIT",
        name="John Watson",
        age=45,
        gender="Male",
        date_of_birth=datetime(1981, 7, 7).date()
    )
    db_session.add(patient)
    await db_session.flush()

    # Setup repositories & services
    repo = EdgeRepository(db_session)
    security_svc = EdgeSecurityService(repo)
    energy_svc = EdgeEnergyService(repo)
    twin_svc = EdgeTwinService(repo)
    event_proc = EdgeEventProcessor()
    sync_svc = EdgeSyncService(repo)

    runtime = EdgeRuntimeService(repo, security_svc, energy_svc, twin_svc, event_proc, sync_svc)

    # Register Device
    device = await runtime.register_device(
        device_name="PulseOx Wearable",
        device_type="WEARABLE",
        serial_number="SN-PULSE-456",
        firmware_version="v1.0.4",
        patient_id=pat_id
    )
    assert device.id is not None
    assert device.status == "REGISTERED"

    # Authenticate Device
    auth_data = await security_svc.authenticate_device(
        serial_number="SN-PULSE-456",
        hardware_token=device.hardware_security_token
    )
    assert auth_data is not None
    assert auth_data["device_id"] == str(device.id)

    # Execute Inference Scheduler
    input_feats = {"heart_rate": 115.0, "oxygen_saturation": 93.0}
    infer_res = await runtime.execute_local_inference(
        device_id=device.id,
        input_features=input_feats,
        framework="tflite",
        offline_mode=True
    )
    assert infer_res["risk_score"] > 0.0
    assert infer_res["framework"] == "tflite"
    assert len(infer_res["decision_support"]) > 0
    assert infer_res["offline_queued"] is True

    # Retrieve queued offline events
    events = await repo.get_pending_offline_events(device.id)
    assert len(events) == 1
    assert events[0].event_type == "LOCAL_INFERENCE_ALERT"
    assert events[0].severity == "HIGH"
