import pytest

@pytest.mark.asyncio
async def test_dshprf_api_flow(client, db_session):
    node_name = "Hospital-Node-Central"
    backup_name = "BACKUP-INTEG-EXERCISE"

    # 1. GET /api/v1/cluster/status
    response = await client.get("/api/v1/cluster/status")
    assert response.status_code == 200
    status_data = response.json()
    assert status_data["status"] == "HEALTHY"
    assert status_data["nodes_count"] == 3

    # 2. POST /api/v1/cluster/scale (evaluate auto-scaling, registers Hospital-Node-Central in db)
    scale_payload = {
        "service_name": "clinical-intelligence",
        "cpu_usage": 92.5
    }
    response = await client.post("/api/v1/cluster/scale", json=scale_payload)
    assert response.status_code == 200
    scale_data = response.json()
    assert scale_data["decision"] == "SCALE_UP"
    assert scale_data["target_replicas"] == 5

    # 3. GET /api/v1/cluster/metrics
    response = await client.get(f"/api/v1/cluster/metrics?node_name={node_name}")
    assert response.status_code == 200
    metrics_data = response.json()
    assert metrics_data["node_name"] == node_name
    assert len(metrics_data["metrics"]) > 0
    assert metrics_data["metrics"][0]["cpu_usage_pct"] == 92.5

    # 4. POST /api/v1/deployment/rollout
    rollout_payload = {
        "service_name": "lifestyle-service",
        "target_version": "v1.2.0-canary",
        "weight_pct": 10.0
    }
    response = await client.post("/api/v1/deployment/rollout", json=rollout_payload)
    assert response.status_code == 201
    rollout_data = response.json()
    assert rollout_data["status"] == "success"
    assert rollout_data["rollout_status"] == "CANARY_ROUTING_ACTIVE"

    # 5. GET /api/v1/deployment/status
    response = await client.get("/api/v1/deployment/status")
    assert response.status_code == 200
    status_list = response.json()
    assert len(status_list) > 0
    assert status_list[0]["service"] == "lifestyle-service"

    # 6. GET /api/v1/resilience/report
    response = await client.get(f"/api/v1/resilience/report?backup_name={backup_name}")
    assert response.status_code == 200
    rep_data = response.json()
    assert rep_data["status"] == "SUCCESS"
    assert "backup_id" in rep_data

    # 7. GET /api/v1/performance/dashboard
    response = await client.get("/api/v1/performance/dashboard")
    assert response.status_code == 200
    perf_data = response.json()
    assert perf_data["active_database_connections"] == 14
    assert len(perf_data["endpoints_performance"]) > 0
