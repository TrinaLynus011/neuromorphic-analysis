import pytest
from uuid import uuid4
from datetime import datetime, timezone
from sqlalchemy.future import select

from app.database.models import Patient
from app.database.models.edge import EdgeDevice

@pytest.fixture
async def setup_integration_patient(db_session):
    pat_id = uuid4()
    patient = Patient(
        id=pat_id,
        patient_id="PT-EDGE-INTEG",
        name="Lana Lang",
        age=28,
        gender="Female",
        date_of_birth=datetime(1998, 10, 10).date()
    )
    db_session.add(patient)
    await db_session.flush()
    await db_session.commit()
    return patient

@pytest.mark.asyncio
async def test_edge_api_complete_lifecycle(client, setup_integration_patient, db_session):
    patient = setup_integration_patient

    # 1. Register Device: POST /api/v1/edge/register
    reg_payload = {
        "device_name": "Integ SmartWatch",
        "device_type": "SMARTWATCH",
        "serial_number": "SN-INTEG-999",
        "firmware_version": "v2.1.0",
        "patient_id": str(patient.id)
    }
    
    response = await client.post("/api/v1/edge/register", json=reg_payload)
    assert response.status_code == 201
    reg_data = response.json()
    assert reg_data["status"] == "success"
    assert reg_data["device_name"] == "Integ SmartWatch"
    assert reg_data["serial_number"] == "SN-INTEG-999"
    device_id = reg_data["device_id"]
    
    # 2. Get Status: GET /api/v1/edge/status
    response = await client.get(f"/api/v1/edge/status?device_id={device_id}")
    assert response.status_code == 200
    status_data = response.json()
    assert status_data["device_id"] == device_id
    assert status_data["status"] == "REGISTERED"

    # 3. Local Inference: POST /api/v1/edge/infer
    infer_payload = {
        "device_id": device_id,
        "input_features": {
            "heart_rate": 115.0,
            "oxygen_saturation": 91.0
        },
        "framework": "tflite",
        "offline_mode": True
    }
    response = await client.post("/api/v1/edge/infer", json=infer_payload)
    assert response.status_code == 200
    infer_data = response.json()
    assert infer_data["framework"] == "tflite"
    assert infer_data["risk_score"] > 0.0
    assert len(infer_data["decision_support"]) > 0
    assert infer_data["offline_queued"] is True

    # 4. Synchronize Edge Queue: POST /api/v1/edge/sync
    sync_payload = {
        "device_id": device_id,
        "sync_direction": "INBOUND",
        "incoming_events": [
            {
                "id": str(uuid4()),
                "severity": "CRITICAL",
                "payload": {"heart_rate": 130.0},
                "local_timestamp": datetime.now(timezone.utc).isoformat()
            }
        ],
        "hospital_sync": False,
        "federated_sync": True,
        "cloud_twin_state": {
            "vitals_hr": 75.0,
            "vitals_spo2": 98.0
        }
    }
    response = await client.post("/api/v1/edge/sync", json=sync_payload)
    assert response.status_code == 200
    sync_data = response.json()
    assert "sync_results" in sync_data
    assert sync_data["sync_results"]["status"] in ("SUCCESS", "CONFLICT")
    assert sync_data["digital_twin_results"]["status"] == "DRIFT_RECOVERED"

    # 5. List Devices: GET /api/v1/edge/devices
    response = await client.get("/api/v1/edge/devices")
    assert response.status_code == 200
    devices_list = response.json()
    assert len(devices_list) >= 1
    assert any(d["device_id"] == device_id for d in devices_list)

    # 6. List Events: GET /api/v1/edge/events
    response = await client.get("/api/v1/edge/events")
    assert response.status_code == 200
    events_list = response.json()
    assert len(events_list) >= 1

    # 7. Get Health Telemetry: GET /api/v1/edge/health
    response = await client.get(f"/api/v1/edge/health?device_id={device_id}")
    assert response.status_code == 200
    health_data = response.json()
    assert health_data["device_id"] == device_id
    assert health_data["status_indicator"] == "HEALTHY"
    assert health_data["cpu_usage_pct"] > 0.0
