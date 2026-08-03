import pytest
from uuid import uuid4

from app.services.dshprf_orchestrator import DshprfComputeOrchestrator
from app.services.dshprf_hpc import DshprfHpcEngine
from app.services.dshprf_resilience import DshprfResilienceManager
from app.services.dshprf_service import DshprfService
from app.repositories.dshprf_repo import DshprfRepository

def test_dshprf_orchestrator():
    orch = DshprfComputeOrchestrator()

    # 1. Canary traffic check
    canary = orch.execute_canary_deployment("readmission-service", "v2.1", canary_weight_pct=15.0)
    assert canary["traffic_routing"]["canary_weight"] == 15.0
    assert canary["promotion_ready"] is False

    # 2. Node workload redistribution check
    redist = orch.trigger_node_failover("Node-Failed-1", ["Node-Active-2", "Node-Active-3"])
    assert redist["failed_node"] == "Node-Failed-1"
    assert len(redist["failover_target_nodes"]) == 2
    assert "patient_vitals_ingestion" in redist["workload_redistribution_map"]


def test_dshprf_hpc_engine():
    engine = DshprfHpcEngine()

    # 1. Distributed sharded inference
    records = [{"id": i} for i in range(100)]
    gpus = ["gpu-node-0", "gpu-node-1"]
    res = engine.execute_sharded_inference(records, gpus)
    assert res["gpu_nodes_active"] == 2
    assert res["total_processed_records"] == 100
    assert res["shards_distribution"]["gpu-node-0"]["records_allocated"] == 50

    # 2. Ingestion pipeline bottleneck check
    pipeline = engine.simulate_streaming_pipeline(buffer_length=200)
    assert len(pipeline["pipeline_stages"]) == 3
    assert pipeline["bottleneck_ms"] == 2.1
    assert pipeline["max_throughput_events_per_second"] > 400.0


def test_dshprf_resilience_circuitbreaker():
    res = DshprfResilienceManager()

    # 1. Success calls keep circuit CLOSED
    c1 = res.execute_with_circuit_breaker("xai-service", request_succeeds=True)
    assert c1["circuit_state"] == "CLOSED"
    assert c1["outcome"] == "SUCCESS"

    # 2. Repeated failure triggers OPEN circuit
    res.execute_with_circuit_breaker("xai-service", request_succeeds=False)
    res.execute_with_circuit_breaker("xai-service", request_succeeds=False)
    c_open = res.execute_with_circuit_breaker("xai-service", request_succeeds=False)
    assert c_open["circuit_state"] == "OPEN"

    # 3. Fast fail when OPEN
    c_fast = res.execute_with_circuit_breaker("xai-service", request_succeeds=True)
    assert c_fast["circuit_state"] == "OPEN"
    assert c_fast["outcome"] == "FAST_FAIL"
    assert c_fast["request_executed"] is False


@pytest.mark.asyncio
async def test_dshprf_database_runs(db_session):
    repo = DshprfRepository(db_session)
    service = DshprfService(repo)

    node_name = "Hospital-Node-Central-Unit"
    
    # 1. Node registrations
    node = await service.register_cluster_node(node_name, "HOSPITAL_SERVER", 8, 16384)
    assert node.node_name == node_name

    # 2. Autoscaling evaluation
    scale_res = await service.evaluate_autoscaling_check("patient-timeline-service", cpu_usage=85.0)
    assert scale_res["decision"] == "SCALE_UP"

    # Verify metrics saved
    metrics = await repo.get_node_metrics(node.id)
    # The evaluation triggers a lookup for "Hospital-Node-Central" which registers it in db.
    # So we can fetch metrics from that registered node or the current one.
    node_central = await repo.get_node_by_name("Hospital-Node-Central")
    metrics_central = await repo.get_node_metrics(node_central.id)
    assert len(metrics_central) > 0
    assert metrics_central[0].cpu_usage_pct == 85.0

    # 3. Canary rollout history
    roll = await service.execute_canary_rollout("wearables-service", "v3.0.1", 20.0)
    assert roll.service_name == "wearables-service"
    assert roll.status == "CANARY_ROUTING_ACTIVE"

    # 4. Disaster recovery Point-in-Time logs
    dr = await service.execute_disaster_recovery_test("BACKUP-WEEKLY-UNIT")
    assert dr["status"] == "SUCCESS"
