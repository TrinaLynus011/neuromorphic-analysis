from sqlalchemy import Column, String, ForeignKey, DateTime, Integer, JSON, Double, Boolean, Text
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class ClusterNode(Base, UUIDMixin, TimestampMixin):
    """
    Registry for distributed computing nodes (home routers, edge servers, or hospital nodes).
    """
    __tablename__ = "distributed_cluster_nodes"
    __table_args__ = {"comment": "Registry for distributed computing cluster nodes"}

    node_name = Column(String(100), unique=True, nullable=False, index=True)
    node_type = Column(String(50), nullable=False, comment="E.g., HOSPITAL_SERVER, EDGE_DEVICE, CLOUD_WORKER")
    status = Column(String(50), default="ACTIVE", nullable=False, comment="ACTIVE, DEGRADED, OFFLINE")
    cpu_capacity_cores = Column(Integer, nullable=False)
    memory_capacity_mb = Column(Integer, nullable=False)

    metrics = relationship("NodeMetric", back_populates="node", cascade="all, delete-orphan")


class NodeMetric(Base, UUIDMixin, TimestampMixin):
    """
    Resource utilization logs tracked for distributed cluster nodes.
    """
    __tablename__ = "distributed_node_metrics"
    __table_args__ = {"comment": "Resource utilization and queue metric logs"}

    node_id = Column(ForeignKey("distributed_cluster_nodes.id", ondelete="CASCADE"), nullable=False, index=True)
    cpu_usage_pct = Column(Double, nullable=False)
    memory_usage_pct = Column(Double, nullable=False)
    prediction_volume = Column(Integer, nullable=False, comment="Active inference volumes counter")
    queue_length = Column(Integer, nullable=False, comment="Event queue backlog")

    node = relationship("ClusterNode", back_populates="metrics")


class ScalingPolicy(Base, UUIDMixin, TimestampMixin):
    """
    Auto-scaling policies mapping threshold rules to replica counts.
    """
    __tablename__ = "distributed_scaling_policies"
    __table_args__ = {"comment": "Autoscaling rules mapping triggers to replica counts"}

    service_name = Column(String(100), unique=True, nullable=False)
    metric_trigger = Column(String(50), nullable=False, comment="CPU, MEMORY, QUEUE_LENGTH")
    scale_up_threshold = Column(Double, nullable=False)
    scale_down_threshold = Column(Double, nullable=False)
    min_replicas = Column(Integer, nullable=False)
    max_replicas = Column(Integer, nullable=False)


class DeploymentHistory(Base, UUIDMixin, TimestampMixin):
    """
    Logs container rollout versions and strategies (Rolling, Canary, Blue-Green).
    """
    __tablename__ = "distributed_deployment_history"
    __table_args__ = {"comment": "Deployment strategy log tracking versions"}

    service_name = Column(String(100), nullable=False)
    deployment_strategy = Column(String(50), nullable=False, comment="CANARY, BLUE_GREEN, ROLLING")
    version = Column(String(50), nullable=False)
    status = Column(String(50), default="COMPLETED", nullable=False, comment="RUNNING, COMPLETED, ROLLED_BACK")


class PerformanceLog(Base, UUIDMixin, TimestampMixin):
    """
    Aggregated SLA logs tracking response latencies, throughput, and error rates.
    """
    __tablename__ = "distributed_performance_logs"
    __table_args__ = {"comment": "SLA performance logs for clinical REST endpoints"}

    endpoint_name = Column(String(150), index=True, nullable=False)
    latency_ms = Column(Double, nullable=False)
    throughput_rps = Column(Double, nullable=False)
    error_rate_pct = Column(Double, nullable=False)


class BackupRegistry(Base, UUIDMixin, TimestampMixin):
    """
    Logs scheduled point-in-time database backups.
    """
    __tablename__ = "distributed_backup_registry"
    __table_args__ = {"comment": "Registry for database backup snapshots"}

    backup_name = Column(String(150), unique=True, nullable=False)
    backup_size_bytes = Column(Integer, nullable=False)
    status = Column(String(50), default="COMPLETED", nullable=False)
    storage_path = Column(String(250), nullable=False)

    recoveries = relationship("RecoveryHistory", back_populates="backup", cascade="all, delete-orphan")


class RecoveryHistory(Base, UUIDMixin, TimestampMixin):
    """
    Logs point-in-time recovery test outcomes and Recovery Time Objectives (RTO).
    """
    __tablename__ = "distributed_recovery_history"
    __table_args__ = {"comment": "Disaster recovery point-in-time validation history"}

    backup_id = Column(ForeignKey("distributed_backup_registry.id", ondelete="CASCADE"), nullable=False, index=True)
    target_environment = Column(String(100), nullable=False)
    recovery_time_seconds = Column(Double, nullable=False, comment="Duration of recovery execution")
    status = Column(String(50), default="SUCCESS", nullable=False)

    backup = relationship("BackupRegistry", back_populates="recoveries")
