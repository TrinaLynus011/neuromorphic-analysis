from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.base import BaseRepository
from app.database.models.dshprf import (
    ClusterNode,
    NodeMetric,
    ScalingPolicy,
    DeploymentHistory,
    PerformanceLog,
    BackupRegistry,
    RecoveryHistory
)

class DshprfRepository(BaseRepository[ClusterNode]):
    """
    Repository for all DSHPRF (Distributed Scalability, HPC & Resilience Framework) database operations.
    """

    def __init__(self, session: AsyncSession):
        super().__init__(model=ClusterNode, session=session)

    async def get_node_by_name(self, name: str) -> Optional[ClusterNode]:
        """Retrieve cluster node by its unique name descriptor."""
        query = select(self.model).filter(self.model.node_name == name)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_cluster_node(
        self,
        node_name: str,
        node_type: str,
        cpu_capacity_cores: int,
        memory_capacity_mb: int,
        status: str = "ACTIVE"
    ) -> ClusterNode:
        """Create or update cluster node registration."""
        existing = await self.get_node_by_name(node_name)
        now = datetime.now(timezone.utc)
        if existing:
            existing.node_type = node_type
            existing.cpu_capacity_cores = cpu_capacity_cores
            existing.memory_capacity_mb = memory_capacity_mb
            existing.status = status
            existing.updated_at = now
            await self.session.flush()
            return existing

        node = ClusterNode(
            node_name=node_name,
            node_type=node_type,
            cpu_capacity_cores=cpu_capacity_cores,
            memory_capacity_mb=memory_capacity_mb,
            status=status
        )
        self.session.add(node)
        await self.session.flush()
        return node

    async def save_node_metric(
        self,
        node_id: UUID,
        cpu_usage_pct: float,
        memory_usage_pct: float,
        prediction_volume: int,
        queue_length: int
    ) -> NodeMetric:
        """Store resource usage metric logs for a node."""
        metric = NodeMetric(
            node_id=node_id,
            cpu_usage_pct=cpu_usage_pct,
            memory_usage_pct=memory_usage_pct,
            prediction_volume=prediction_volume,
            queue_length=queue_length
        )
        self.session.add(metric)
        await self.session.flush()
        return metric

    async def get_node_metrics(self, node_id: UUID, limit: int = 10) -> List[NodeMetric]:
        """Retrieve recent resource usage metrics logged under a node."""
        query = select(NodeMetric).filter(NodeMetric.node_id == node_id).order_by(NodeMetric.created_at.desc()).limit(limit)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_scaling_policy(
        self,
        service_name: str,
        metric_trigger: str,
        scale_up_threshold: float,
        scale_down_threshold: float,
        min_replicas: int,
        max_replicas: int
    ) -> ScalingPolicy:
        """Create or update autoscaling rule settings."""
        query = select(ScalingPolicy).filter(ScalingPolicy.service_name == service_name)
        result = await self.session.execute(query)
        existing = result.scalars().first()

        now = datetime.now(timezone.utc)
        if existing:
            existing.metric_trigger = metric_trigger
            existing.scale_up_threshold = scale_up_threshold
            existing.scale_down_threshold = scale_down_threshold
            existing.min_replicas = min_replicas
            existing.max_replicas = max_replicas
            existing.updated_at = now
            await self.session.flush()
            return existing

        policy = ScalingPolicy(
            service_name=service_name,
            metric_trigger=metric_trigger,
            scale_up_threshold=scale_up_threshold,
            scale_down_threshold=scale_down_threshold,
            min_replicas=min_replicas,
            max_replicas=max_replicas
        )
        self.session.add(policy)
        await self.session.flush()
        return policy

    async def save_deployment_history(
        self,
        service_name: str,
        deployment_strategy: str,
        version: str,
        status: str = "COMPLETED"
    ) -> DeploymentHistory:
        """Log rolling, canary, or blue-green version upgrades."""
        dep = DeploymentHistory(
            service_name=service_name,
            deployment_strategy=deployment_strategy,
            version=version,
            status=status
        )
        self.session.add(dep)
        await self.session.flush()
        return dep

    async def get_deployment_history(self, limit: int = 5) -> List[DeploymentHistory]:
        """Fetch deployment version rollout history logs."""
        query = select(DeploymentHistory).order_by(DeploymentHistory.created_at.desc()).limit(limit)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_performance_log(
        self,
        endpoint_name: str,
        latency_ms: float,
        throughput_rps: float,
        error_rate_pct: float
    ) -> PerformanceLog:
        """Store performance statistics logged for clinical endpoints."""
        log = PerformanceLog(
            endpoint_name=endpoint_name,
            latency_ms=latency_ms,
            throughput_rps=throughput_rps,
            error_rate_pct=error_rate_pct
        )
        self.session.add(log)
        await self.session.flush()
        return log

    async def save_backup_registry(
        self,
        backup_name: str,
        backup_size_bytes: int,
        storage_path: str,
        status: str = "COMPLETED"
    ) -> BackupRegistry:
        """Log point-in-time database backup registry."""
        query = select(BackupRegistry).filter(BackupRegistry.backup_name == backup_name)
        result = await self.session.execute(query)
        existing = result.scalars().first()

        if existing:
            existing.backup_size_bytes = backup_size_bytes
            existing.storage_path = storage_path
            existing.status = status
            existing.updated_at = datetime.now(timezone.utc)
            await self.session.flush()
            return existing

        backup = BackupRegistry(
            backup_name=backup_name,
            backup_size_bytes=backup_size_bytes,
            storage_path=storage_path,
            status=status
        )
        self.session.add(backup)
        await self.session.flush()
        return backup

    async def save_recovery_history(
        self,
        backup_id: UUID,
        target_environment: str,
        recovery_time_seconds: float,
        status: str = "SUCCESS"
    ) -> RecoveryHistory:
        """Log backup restoration outcomes."""
        rec = RecoveryHistory(
            backup_id=backup_id,
            target_environment=target_environment,
            recovery_time_seconds=recovery_time_seconds,
            status=status
        )
        self.session.add(rec)
        await self.session.flush()
        return rec
