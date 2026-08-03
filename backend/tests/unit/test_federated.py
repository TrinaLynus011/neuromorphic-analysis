import pytest
from uuid import uuid4
from datetime import datetime, timezone

from app.database.models.federated import (
    FederationSession, 
    HospitalNodeRegistry, 
    FederatedModel, 
    AggregationHistory, 
    PrivacyBudget
)
from app.services.federation_coordinator import FederationCoordinator
from app.services.privacy_engine import PrivacyEngine
from app.services.aggregation_engine import AggregationEngine

@pytest.mark.asyncio
async def test_federation_lifecycle(db_session):
    coordinator = FederationCoordinator(db_session)

    # 1. Start session
    session = await coordinator.start_session("readmission_cohort_2026")
    assert session.id is not None
    assert session.session_name == "readmission_cohort_2026"
    assert session.status == "STARTED"
    assert session.round_num == 1

    # 2. Register Hospital Nodes
    node1 = await coordinator.register_hospital("St. Jude Research", "https://stjude.neucareflow.org/api")
    node2 = await coordinator.register_hospital("Mayo Clinic Collaboration", "https://mayo.neucareflow.org/api")

    assert node1.id is not None
    assert node1.hospital_name == "St. Jude Research"
    assert node2.id is not None

    # Check budgets
    budget1 = await coordinator.repo.get_privacy_budget(node1.id)
    assert budget1 is not None
    assert budget1.spent_epsilon == 0.0
    assert budget1.epsilon_limit == 8.0


@pytest.mark.asyncio
async def test_privacy_engine():
    engine = PrivacyEngine(sensitivity=1.0)

    # 1. Gradient Clipping
    weights = {"w1": 3.0, "w2": 4.0}  # L2 norm = sqrt(9 + 16) = 5.0
    clipped = engine.clip_gradients(weights, max_norm=1.0)
    # L2 norm of clipped should be 1.0 (scale = 1/5 = 0.2)
    assert clipped["w1"] == pytest.approx(0.6)
    assert clipped["w2"] == pytest.approx(0.8)

    # 2. Noise Injection
    noisified = engine.inject_noise(clipped, epsilon=1.5, delta=1e-5)
    assert noisified["w1"] != clipped["w1"]
    assert len(noisified) == 2


@pytest.mark.asyncio
async def test_aggregation_algorithms():
    engine = AggregationEngine()

    updates = [
        {"weights": {"w1": 0.5, "w2": -1.0}, "sample_size": 100, "loss": 0.1},
        {"weights": {"w1": 0.8, "w2": -0.8}, "sample_size": 200, "loss": 0.2}
    ]

    # 1. FedAvg
    # w1 = (0.5 * 100 + 0.8 * 200) / 300 = (50 + 160) / 300 = 210/300 = 0.70
    # w2 = (-1.0 * 100 + -0.8 * 200) / 300 = (-100 - 160) / 300 = -260/300 = -0.867
    weights, loss = engine.aggregate("FedAvg", updates)
    assert round(weights["w1"], 3) == 0.70
    assert round(weights["w2"], 3) == -0.867
    assert round(loss, 3) == 0.167

    # 2. FedProx
    base = {"w1": 0.6, "w2": -0.9}
    weights_prox, loss_prox = engine.aggregate("FedProx", updates, base_weights=base)
    assert "w1" in weights_prox
    assert weights_prox["w1"] != weights["w1"]  # proximal constraint shifts them


@pytest.mark.asyncio
async def test_federation_coordinator_rounds(db_session):
    coordinator = FederationCoordinator(db_session)

    # Setup session & nodes
    session = await coordinator.start_session("snn_readmissions_round")
    node1 = await coordinator.register_hospital("St. Jude", "https://stjude.api")
    node2 = await coordinator.register_hospital("Mayo", "https://mayo.api")

    updates = [
        {
            "hospital_id": node1.id,
            "local_weights": {"conv1.weight": 0.25, "conv1.bias": -0.05, "fc1.weight": -0.38, "fc1.bias": 0.75},
            "sample_size": 100,
            "local_loss": 0.12
        },
        {
            "hospital_id": node2.id,
            "local_weights": {"conv1.weight": 0.15, "conv1.bias": 0.08, "fc1.weight": -0.42, "fc1.bias": 0.82},
            "sample_size": 150,
            "local_loss": 0.16
        }
    ]

    # Run round
    new_model = await coordinator.process_training_round(
        session.id,
        "FedAvg",
        updates
    )

    assert new_model.version == 2
    assert "conv1.weight" in new_model.global_weights
    assert session.round_num == 2

    # Check database records
    history = await coordinator.repo.get_aggregation_history(session.id)
    assert len(history) == 1
    assert history[0].round_num == 1
    assert history[0].algorithm_used == "FedAvg"

    # Check budget spent
    budget = await coordinator.repo.get_privacy_budget(node1.id)
    assert budget.spent_epsilon == 1.2
