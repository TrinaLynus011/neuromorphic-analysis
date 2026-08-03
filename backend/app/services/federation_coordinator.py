import logging
import time
from uuid import UUID, uuid4
from typing import List, Dict, Any, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.database.models.federated import (
    FederationSession, 
    HospitalNodeRegistry, 
    FederatedModel, 
    AggregationHistory, 
    PrivacyBudget, 
    CommunicationLog
)
from app.repositories.federated_repository import FederatedRepository
from app.services.aggregation_engine import AggregationEngine
from app.services.privacy_engine import PrivacyEngine

logger = logging.getLogger(__name__)

class FederationCoordinator:
    """
    Coordinates multi-site training sessions, schedules communication rounds,
    validates DP budgets, and logs transmission latencies.
    """
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = FederatedRepository(session)
        self.aggregator = AggregationEngine()
        self.privacy_engine = PrivacyEngine(sensitivity=1.2)

    async def start_session(self, name: str) -> FederationSession:
        """Starts a new collaborative federated learning cohort session."""
        session = FederationSession(
            id=uuid4(),
            session_name=name,
            status="STARTED",
            round_num=1
        )
        await self.repo.save(session)
        
        # Save initial global model state for this session
        initial_weights = {"conv1.weight": 0.12, "conv1.bias": 0.05, "fc1.weight": -0.45, "fc1.bias": 0.88}
        model = FederatedModel(
            id=uuid4(),
            session_id=session.id,
            model_type="SNN_READMISSION",
            version=1,
            global_weights=initial_weights
        )
        await self.repo.save_model(model)
        
        logger.info(f"Started Federated Session '{name}' (ID: {session.id})")
        return session

    async def register_hospital(self, name: str, endpoint: str, public_key: str = None) -> HospitalNodeRegistry:
        """Registers a participating clinical site and configures its privacy limits."""
        existing = await self.repo.get_hospital_by_name(name)
        if existing:
            logger.info(f"Hospital '{name}' is already registered.")
            return existing

        node = HospitalNodeRegistry(
            id=uuid4(),
            hospital_name=name,
            api_endpoint=endpoint,
            public_key=public_key,
            is_active=True
        )
        await self.repo.save_hospital(node)

        # Initialize privacy budget (Epsilon=8.0, Delta=1e-5 limit)
        budget = PrivacyBudget(
            id=uuid4(),
            hospital_id=node.id,
            epsilon_limit=8.0,
            delta_limit=1e-5,
            spent_epsilon=0.0,
            spent_delta=0.0
        )
        await self.repo.save_privacy_budget(budget)

        logger.info(f"Registered Hospital Node '{name}' and initialized privacy budget tracking.")
        return node

    async def process_training_round(
        self, 
        session_id: UUID, 
        algorithm: str, 
        updates: List[Dict[str, Any]]
    ) -> FederatedModel:
        """
        Processes a communication round: applies Differential Privacy (clipping and noise)
        to client parameters, aggregates values, verifies budget consumption, and publishes global weights.
        """
        start_time = time.perf_counter()

        session = await self.repo.get_session(session_id)
        if not session:
            raise ValueError(f"Federation session not found: {session_id}")

        # Fetch latest global model weights
        latest_model = await self.repo.get_latest_model(session_id)
        base_weights = latest_model.global_weights if latest_model else None

        processed_updates = []
        contributing_node_ids = []

        # 1. Apply Differential Privacy and check budgets for each node update
        for up in updates:
            node_id = up["hospital_id"]
            local_raw_weights = up["local_weights"]
            sample_size = up["sample_size"]
            local_loss = up.get("local_loss", 0.15)

            # Check registration
            node = await self.repo.get_hospital_by_id(node_id)
            if not node or not node.is_active:
                logger.warning(f"Skipping update from inactive/unregistered node {node_id}")
                continue

            # Verify and update privacy budget
            budget = await self.repo.get_privacy_budget(node.id)
            if budget:
                # Spend 1.2 Epsilon, 1e-6 Delta per round
                _, exhausted = self.privacy_engine.update_budget(
                    budget, 
                    epsilon_spent=1.2, 
                    delta_spent=1e-6
                )
                if exhausted:
                    logger.warning(f"Skipping node {node.hospital_name} due to privacy budget exhaustion.")
                    continue
                await self.repo.save_privacy_budget(budget)

            # Apply gradient clipping
            clipped = self.privacy_engine.clip_gradients(local_raw_weights, max_norm=1.5)
            # Inject noise
            noisified = self.privacy_engine.inject_noise(clipped, epsilon=1.2, delta=1e-6)

            processed_updates.append({
                "weights": noisified,
                "sample_size": sample_size,
                "loss": local_loss
            })
            contributing_node_ids.append(str(node_id))

            # Log communication metrics
            end_comm_time = time.perf_counter()
            latency = int((end_comm_time - start_time) * 1000)
            comm_log = CommunicationLog(
                id=uuid4(),
                session_id=session_id,
                node_id=node.id,
                action_type="WEIGHT_UPLOAD",
                payload_size_kb=len(str(noisified)) // 1000 + 1,
                latency_ms=latency,
                status="SUCCESS"
            )
            await self.repo.save_comm_log(comm_log)

        if not processed_updates:
            raise ValueError("No valid updates contributed to this round aggregation.")

        # 2. Parameter Aggregation
        global_weights, avg_loss = self.aggregator.aggregate(
            algorithm=algorithm,
            updates=processed_updates,
            base_weights=base_weights
        )

        # 3. Save new FederatedModel version
        session.round_num += 1
        new_version = FederatedModel(
            id=uuid4(),
            session_id=session_id,
            model_type="SNN_READMISSION",
            version=session.round_num,
            global_weights=global_weights
        )
        await self.repo.save_model(new_version)

        # 4. Log to AggregationHistory
        history = AggregationHistory(
            id=uuid4(),
            session_id=session_id,
            round_num=session.round_num - 1,
            algorithm_used=algorithm,
            participating_nodes=contributing_node_ids,
            aggregation_loss=avg_loss
        )
        await self.repo.save_aggregation(history)

        logger.info(
            f"Completed collaborative round {session.round_num - 1} using {algorithm}. "
            f"Global Loss: {avg_loss:.4f}."
        )
        return new_version
