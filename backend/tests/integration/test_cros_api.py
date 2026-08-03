import pytest
from uuid import uuid4

@pytest.mark.asyncio
async def test_cros_api_endpoints_flow(client, db_session):
    # 1. POST /api/v1/research/project (Initialize Project, Hypotheses, Protocol)
    project_payload = {
        "title": "Clinical Efficacy of Spiking Neural Nets in Post-Discharge Readmission Studies",
        "pi": "Dr. Joan Watson",
        "description": "Evaluation of Norse SNN models vs XGBoost baseline classifiers.",
        "research_question": "Does Norse SNN lower readmission prediction latency while maintaining high sensitivity?",
        "hypothesis_statement": "Norse SNN reduces prediction latency under 1.5ms with AUROC >= 0.85.",
        "protocol_name": "SNN-READM-PROTO-2026",
        "study_design": "OBSERVATIONAL_COHORT",
        "inclusion_criteria": ["Adult patients discharged post-discharge", "Heart rate > 40 bpm"],
        "exclusion_criteria": ["Hospice care admissions", "Sensor failure alerts recorded"]
    }
    response = await client.post("/api/v1/research/project", json=project_payload)
    assert response.status_code == 201
    proj_data = response.json()
    assert proj_data["status"] == "INITIALIZED"
    project_id = proj_data["project_id"]

    # 2. POST /api/v1/research/experiment
    exp_payload = {
        "experiment_id": str(uuid4()),
        "run_id": str(uuid4()),
        "random_seed": 101,
        "config_snapshot": {"learning_rate": 0.002, "epochs": 20}
    }
    response = await client.post("/api/v1/research/experiment", json=exp_payload)
    assert response.status_code == 201
    exp_data = response.json()
    assert exp_data["status"] == "success"
    assert exp_data["random_seed"] == 101

    # 3. GET /api/v1/research/protocol
    response = await client.get(f"/api/v1/research/protocol?project_id={project_id}")
    assert response.status_code == 200
    protocol_data = response.json()
    assert protocol_data["protocol_name"] == "SNN-READM-PROTO-2026"
    assert "inclusion_criteria" in protocol_data

    # 4. GET /api/v1/research/reproducibility
    response = await client.get("/api/v1/research/reproducibility?limit=5")
    assert response.status_code == 200
    logs = response.json()
    assert len(logs) >= 1
    assert logs[0]["git_commit"] == "9a74fc99be524cf92cb8691b01c34a2e5891bf42"

    # 5. GET /api/v1/research/metrics
    response = await client.get("/api/v1/research/metrics")
    assert response.status_code == 200
    metrics_data = response.json()
    assert "t_test" in metrics_data
    assert "effect_size_cohens_d" in metrics_data
    assert "confidence_interval_95" in metrics_data

    # 6. GET /api/v1/research/publication
    response = await client.get(f"/api/v1/research/publication?project_id={project_id}")
    assert response.status_code == 200
    pub_data = response.json()
    assert "\\begin{table}" in pub_data["latex_table"]
    assert "Dr. Joan Watson" in pub_data["bibtex_citation"]
    assert "Methodology Report" in pub_data["methodology_report"]
    assert "Histogram:" in pub_data["data_distribution_chart"]

    # 7. GET /api/v1/research/dashboard
    response = await client.get(f"/api/v1/research/dashboard?project_id={project_id}")
    assert response.status_code == 200
    dash_data = response.json()
    assert dash_data["title"] == "Clinical Efficacy of Spiking Neural Nets in Post-Discharge Readmission Studies"
    assert dash_data["reproducibility_score_pct"] == 98.5
    assert dash_data["publication_readiness_index"] == 92.0
