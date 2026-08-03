import pytest
from uuid import uuid4, UUID
from datetime import datetime, timezone

from app.main import app
from app.dependencies.auth_deps import get_current_user
from app.database.models import User, Role, Permission

@pytest.fixture
async def setup_test_auth_ref(db_session):
    # 1. Create permission
    perm_read = Permission(name="read_patient")
    perm_write = Permission(name="write_patient")
    db_session.add_all([perm_read, perm_write])
    await db_session.flush()

    # 2. Create role
    role = Role(name="Clinician", permissions=[perm_read, perm_write])
    db_session.add(role)
    await db_session.flush()

    # 3. Create user
    user = User(
        email="researcher@neucare.org",
        hashed_password="dummy_hashed_password",
        name="Dr. Research Lead",
        is_active=True,
        roles=[role]
    )
    db_session.add(user)
    await db_session.flush()
    await db_session.commit()
    return user

@pytest.mark.asyncio
async def test_research_api_endpoints_flow(client, setup_test_auth_ref, db_session):
    test_user = setup_test_auth_ref

    # Override authentication
    async def mock_get_current_user():
        return test_user

    app.dependency_overrides[get_current_user] = mock_get_current_user

    # 1. Generate dataset
    ds_payload = {
        "num_patients": 10,
        "disease_prevalence": 0.3,
        "vital_anomaly_rate": 0.15,
        "version_str": "ds_integration_test"
    }
    response = await client.post("/api/v1/research/generate-dataset", json=ds_payload)
    assert response.status_code == 201
    data = response.json()
    assert data["version_string"] == "ds_integration_test"
    assert data["record_count"] == 10

    # 2. Run the complete pipeline
    run_payload = {
        "experiment_name": "Readmission Benchmark Experiment",
        "description": "Evaluate classical classifiers vs baseline",
        "num_patients": 12,
        "random_seed": 101
    }
    response = await client.post("/api/v1/research/run", json=run_payload)
    assert response.status_code == 201
    run_data = response.json()
    assert run_data["status"] == "success"
    assert "experiment_id" in run_data
    exp_id = run_data["experiment_id"]

    # 3. Benchmark models on the experiment
    bench_payload = {
        "experiment_id": exp_id,
        "test_size": 0.25,
        "random_seed": 42
    }
    response = await client.post("/api/v1/research/benchmark", json=bench_payload)
    assert response.status_code == 200
    bench_results = response.json()
    assert len(bench_results) == 4

    # 4. List experiments
    response = await client.get("/api/v1/research/experiments")
    assert response.status_code == 200
    exps = response.json()
    assert len(exps) >= 1

    # 5. Get benchmark results
    response = await client.get(f"/api/v1/research/results?experiment_id={exp_id}")
    assert response.status_code == 200
    res = response.json()
    assert len(res) >= 4

    # 6. Get reproducible metrics (stat validation, xai, interventions)
    response = await client.get(f"/api/v1/research/metrics?experiment_id={exp_id}")
    assert response.status_code == 200
    metrics = response.json()
    assert "statistical_validation" in metrics
    assert "explainability_evaluation" in metrics
    assert "intervention_evaluation" in metrics

    # 7. List figures
    response = await client.get("/api/v1/research/figures")
    assert response.status_code == 200
    figures = response.json()
    assert isinstance(figures, list)

    # 8. Get paper assets
    response = await client.get("/api/v1/research/paper-assets")
    assert response.status_code == 200
    assets = response.json()
    assert "latex_table_code" in assets
    assert "csv_file_url" in assets

    # Clean overrides
    app.dependency_overrides.clear()
