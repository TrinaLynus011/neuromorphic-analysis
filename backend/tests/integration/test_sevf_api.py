import pytest

@pytest.mark.asyncio
async def test_sevf_api_flow(client, db_session):
    project_name = "NEUCAREFLOW_VALID_STUDY"

    # 1. POST /api/v1/validation/run
    payload = {
        "project_name": project_name,
        "seed": 42
    }
    response = await client.post("/api/v1/validation/run", json=payload)
    assert response.status_code == 201
    run_data = response.json()
    assert run_data["status"] == "success"
    assert "run_id" in run_data
    run_id = run_data["run_id"]

    # 2. GET /api/v1/validation/report
    response = await client.get(f"/api/v1/validation/report?run_id={run_id}")
    assert response.status_code == 200
    rep_data = response.json()
    assert rep_data["run_id"] == run_id
    assert rep_data["publication_readiness_score"] == 95.0

    # 3. GET /api/v1/validation/statistics
    response = await client.get(f"/api/v1/validation/statistics?run_id={run_id}")
    assert response.status_code == 200
    stats_list = response.json()
    assert len(stats_list) == 3
    assert stats_list[0]["test_name"] == "Paired t-test"
    assert stats_list[0]["is_significant"] is True

    # 4. GET /api/v1/validation/ablation
    response = await client.get(f"/api/v1/validation/ablation?run_id={run_id}")
    assert response.status_code == 200
    ab_list = response.json()
    assert len(ab_list) == 9
    assert ab_list[-1]["configuration"] == "+ Full NeuCareFlow"

    # 5. GET /api/v1/validation/reproducibility
    response = await client.get(f"/api/v1/validation/reproducibility?run_id={run_id}")
    assert response.status_code == 200
    rep_logs = response.json()
    assert len(rep_logs) == 1
    assert rep_logs[0]["random_seed"] == 42

    # 6. GET /api/v1/validation/evidence
    response = await client.get(f"/api/v1/validation/evidence?run_id={run_id}")
    assert response.status_code == 200
    assets = response.json()
    assert len(assets) == 2
    assert assets[0]["asset_type"] == "LATEX_TABLE"
