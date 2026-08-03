import pytest

@pytest.mark.asyncio
async def test_caebf_api_endpoints_flow(client, db_session):
    run_name = "CAEBF-INTEG-RUN-2026"

    # 1. POST /api/v1/benchmark/run (Trigger Benchmark Suite)
    run_payload = {
        "name": run_name,
        "config": {
            "eval_cohort": "COHORT_INTEG_DISCHARGE",
            "adversarial_test_active": True
        }
    }
    response = await client.post("/api/v1/benchmark/run", json=run_payload)
    assert response.status_code == 201
    run_data = response.json()
    assert run_data["status"] == "success"
    assert run_data["run_name"] == run_name

    # 2. GET /api/v1/benchmark/results
    response = await client.get(f"/api/v1/benchmark/results?run_name={run_name}")
    assert response.status_code == 200
    res_data = response.json()
    assert res_data["status"] == "COMPLETED"
    assert len(res_data["metrics"]) > 0
    assert len(res_data["model_rankings"]) > 0

    # 3. GET /api/v1/benchmark/models
    response = await client.get(f"/api/v1/benchmark/models?run_name={run_name}")
    assert response.status_code == 200
    models_data = response.json()
    assert "Norse_SNN" in models_data["models_evaluated"]

    # 4. GET /api/v1/benchmark/statistics
    response = await client.get(f"/api/v1/benchmark/statistics?run_name={run_name}")
    assert response.status_code == 200
    stats_list = response.json()
    assert len(stats_list) == 3
    assert any(s["test_name"] == "anova_one_way" for s in stats_list)

    # 5. GET /api/v1/benchmark/publication
    response = await client.get(f"/api/v1/benchmark/publication?run_name={run_name}")
    assert response.status_code == 200
    pub_data = response.json()
    assert "<svg" in pub_data["roc_curve_svg"]
    assert "<svg" in pub_data["pr_curve_svg"]
    assert "\\begin{table}" in pub_data["latex_ablation_table"]

    # 6. GET /api/v1/benchmark/report
    response = await client.get(f"/api/v1/benchmark/report?run_name={run_name}")
    assert response.status_code == 200
    report_data = response.json()
    assert "CLINICAL AI EVALUATION & BENCHMARKING REPORT" in report_data["report_summary"]
    assert "gender_fairness" in report_data["fairness_analysis"]
    assert "noise_stability" in report_data["robustness_stresstest"]
