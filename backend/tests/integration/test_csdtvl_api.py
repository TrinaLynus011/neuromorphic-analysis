import pytest
from uuid import uuid4

@pytest.mark.asyncio
async def test_csdtvl_api_flow(client, db_session):
    session_name = "SIM-INTEG-SESSION-2026"
    trial_name = "TRIAL-INTEG-ADHERENCE"

    # 1. POST /api/v1/simulation/run (Trigger Patient simulation)
    run_payload = {
        "name": session_name,
        "config": {
            "patient_id": "PAT-INTEG-99",
            "vitals": {"heart_rate": 86.0, "oxygen_saturation": 94.5, "temperature": 37.2},
            "steps": 6
        }
    }
    response = await client.post("/api/v1/simulation/run", json=run_payload)
    assert response.status_code == 201
    run_data = response.json()
    assert run_data["status"] == "success"
    assert run_data["session_name"] == session_name

    # 2. POST /api/v1/simulation/scenario
    scenario_payload = {
        "name": "Scenario-Poor-Adherence",
        "description": "Simulation with 50% medication adherence overrides",
        "parameters": {"medication_adherence": 0.5}
    }
    response = await client.post("/api/v1/simulation/scenario", json=scenario_payload)
    assert response.status_code == 201
    scenario_data = response.json()
    assert scenario_data["status"] == "success"
    assert scenario_data["scenario_name"] == "Scenario-Poor-Adherence"

    # 3. POST /api/v1/simulation/trial
    trial_payload = {
        "name": trial_name,
        "cohort_size": 15
    }
    response = await client.post("/api/v1/simulation/trial", json=trial_payload)
    assert response.status_code == 201
    trial_data = response.json()
    assert trial_data["status"] == "success"
    assert trial_data["trial_name"] == trial_name

    # 4. GET /api/v1/simulation/results
    response = await client.get(f"/api/v1/simulation/results?session_name={session_name}")
    assert response.status_code == 200
    res_data = response.json()
    assert res_data["session_name"] == session_name
    assert len(res_data["trajectory"]) == 6

    # 5. GET /api/v1/simulation/evidence
    response = await client.get(f"/api/v1/simulation/evidence?trial_name={trial_name}")
    assert response.status_code == 200
    evidence_data = response.json()
    assert evidence_data["trial_name"] == trial_name
    assert len(evidence_data["evidence_reports"]) > 0

    # 6. GET /api/v1/simulation/twin
    response = await client.get(f"/api/v1/simulation/twin?session_name={session_name}")
    assert response.status_code == 200
    twin_data = response.json()
    assert twin_data["twin_fidelity"] > 0.90

    # 7. GET /api/v1/simulation/report
    response = await client.get(f"/api/v1/simulation/report?session_name={session_name}")
    assert response.status_code == 200
    report_data = response.json()
    assert "CLINICAL SIMULATION & DIGITAL TWIN VALIDATION REPORT" in report_data["report_summary"]
    assert "counterfactual_adherence" in report_data
