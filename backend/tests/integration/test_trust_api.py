import pytest
from uuid import uuid4
from datetime import datetime, timezone

from app.database.models import Patient
from app.database.models.prediction import PredictionModel

@pytest.fixture
async def setup_trust_patient_and_model(db_session):
    # Setup Patient
    pat_id = uuid4()
    patient = Patient(
        id=pat_id,
        patient_id="PT-TRUST-INTEG",
        name="Diana Prince",
        age=32,
        gender="Female",
        date_of_birth=datetime(1994, 4, 4).date()
    )
    db_session.add(patient)
    
    # Setup Model
    model = PredictionModel(
        id=uuid4(),
        name="trust_model_integ",
        version="3.0.0",
        architecture_type="classical",
        is_active=True
    )
    db_session.add(model)
    
    await db_session.flush()
    await db_session.commit()
    return patient, model

@pytest.mark.asyncio
async def test_trust_api_endpoints_flow(client, setup_trust_patient_and_model, db_session):
    patient, model = setup_trust_patient_and_model

    # 1. GET /api/v1/trust/compliance (Seeds defaults and returns)
    response = await client.get("/api/v1/trust/compliance")
    assert response.status_code == 200
    comp_data = response.json()
    assert "overall_compliance_score" in comp_data
    assert comp_data["overall_compliance_score"] == 100.0
    assert len(comp_data["control_mappings"]) > 0

    # 2. GET /api/v1/trust/status
    response = await client.get("/api/v1/trust/status")
    assert response.status_code == 200
    status_data = response.json()
    assert status_data["status"] == "SECURE"

    # 3. POST /api/v1/trust/consent
    consent_payload = {
        "patient_id": str(patient.id),
        "consent_type": "RESEARCH",
        "status": "GRANTED",
        "signature_proof": "PROOF-SIG-999",
        "ip_address": "192.168.1.10"
    }
    response = await client.post("/api/v1/trust/consent", json=consent_payload)
    assert response.status_code == 201
    consent_res = response.json()
    assert consent_res["status"] == "success"
    assert consent_res["consent_status"] == "GRANTED"

    # 4. GET /api/v1/trust/audit (Verifies consent action is logged in audit trails)
    response = await client.get("/api/v1/trust/audit?limit=10")
    assert response.status_code == 200
    audits = response.json()
    assert len(audits) >= 1
    assert any("CONSENT_GRANTED" in a["action"] for a in audits)

    # 5. GET /api/v1/trust/score
    response = await client.get("/api/v1/trust/score?drift=0.01&confidence=0.98")
    assert response.status_code == 200
    score_data = response.json()
    assert score_data["overall_trust_score"] > 90.0

    # 6. GET /api/v1/trust/governance
    response = await client.get(f"/api/v1/trust/governance?model_id={model.id}")
    assert response.status_code == 200
    gov_list = response.json()
    assert len(gov_list) == 0 # No governance history logs recorded yet for this model

    # 7. GET /api/v1/trust/model
    response = await client.get(f"/api/v1/trust/model?model_id={model.id}")
    assert response.status_code == 200
    model_data = response.json()
    assert model_data["model_id"] == str(model.id)
    assert "dataset_lineage" in model_data
