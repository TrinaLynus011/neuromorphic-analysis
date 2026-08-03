from sqlalchemy import Column, String, ForeignKey, DateTime, Integer, JSON, Double, Boolean, Text
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class FederationSession(Base, UUIDMixin, TimestampMixin):
    """
    Tracks federated learning collaboration session states and active rounds.
    """
    __tablename__ = "federation_sessions"
    __table_args__ = {"comment": "Federated learning active session tracking"}

    session_name = Column(String(100), nullable=False, comment="Descriptive session identifier")
    status = Column(String(50), default="STARTED", nullable=False, comment="E.g. STARTED, AGGREGATING, COMPLETED")
    round_num = Column(Integer, default=1, nullable=False, comment="Current synchronization round")

    models = relationship("FederatedModel", back_populates="session", cascade="all, delete-orphan")
    aggregations = relationship("AggregationHistory", back_populates="session", cascade="all, delete-orphan")
    logs = relationship("CommunicationLog", back_populates="session", cascade="all, delete-orphan")


class HospitalNodeRegistry(Base, UUIDMixin, TimestampMixin):
    """
    Registrar of active clinical node sites participating in training.
    """
    __tablename__ = "hospital_node_registries"
    __table_args__ = {"comment": "Registered participating hospital client nodes"}

    hospital_name = Column(String(100), unique=True, nullable=False, comment="Hospital identifier")
    api_endpoint = Column(String(255), nullable=False, comment="Secure client API base URL")
    public_key = Column(Text, nullable=True, comment="RSA/ECC public key for payload signature verifications")
    is_active = Column(Boolean, default=True, nullable=False, comment="Participation flag")

    budgets = relationship("PrivacyBudget", back_populates="hospital", cascade="all, delete-orphan")
    logs = relationship("CommunicationLog", back_populates="node", cascade="all, delete-orphan")


class FederatedModel(Base, UUIDMixin, TimestampMixin):
    """
    Global aggregated neural network models.
    """
    __tablename__ = "federated_models"
    __table_args__ = {"comment": "Global aggregated models history"}

    session_id = Column(ForeignKey("federation_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    model_type = Column(String(100), nullable=False, comment="E.g. SNN_READMISSION, CNN_HEART_RATE")
    version = Column(Integer, default=1, nullable=False)
    global_weights = Column(JSON, nullable=False, comment="Aggregated model state dictionary tensors")

    session = relationship("FederationSession", back_populates="models")


class AggregationHistory(Base, UUIDMixin, TimestampMixin):
    """
    Logs of executed aggregation rounds and algorithms.
    """
    __tablename__ = "aggregation_histories"
    __table_args__ = {"comment": "History of round-by-round parameter aggregation execution"}

    session_id = Column(ForeignKey("federation_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    round_num = Column(Integer, nullable=False)
    algorithm_used = Column(String(50), nullable=False, comment="E.g. FedAvg, FedProx, FedNova")
    participating_nodes = Column(JSON, nullable=False, comment="List of node IDs that contributed weights")
    aggregation_loss = Column(Double, nullable=True, comment="Aggregated global loss evaluation")

    session = relationship("FederationSession", back_populates="aggregations")


class PrivacyBudget(Base, UUIDMixin, TimestampMixin):
    """
    Privacy budget tracking for Differential Privacy (DP).
    """
    __tablename__ = "privacy_budgets"
    __table_args__ = {"comment": "Epsilon/Delta differential privacy spent budgets per node"}

    hospital_id = Column(ForeignKey("hospital_node_registries.id", ondelete="CASCADE"), nullable=False, index=True)
    epsilon_limit = Column(Double, default=10.0, nullable=False, comment="Target max privacy budget epsilon")
    delta_limit = Column(Double, default=1e-5, nullable=False, comment="Target max privacy budget delta")
    spent_epsilon = Column(Double, default=0.0, nullable=False, comment="Spent epsilon privacy budget")
    spent_delta = Column(Double, default=0.0, nullable=False, comment="Spent delta privacy budget")

    hospital = relationship("HospitalNodeRegistry", back_populates="budgets")


class CommunicationLog(Base, UUIDMixin, TimestampMixin):
    """
    Network performance logs and payload sizes.
    """
    __tablename__ = "communication_logs"
    __table_args__ = {"comment": "Federated communication payload audit logs"}

    session_id = Column(ForeignKey("federation_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    node_id = Column(ForeignKey("hospital_node_registries.id", ondelete="CASCADE"), nullable=False, index=True)
    action_type = Column(String(100), nullable=False, comment="E.g. WEIGHTS_UPLOAD, MODEL_DOWNLOAD")
    payload_size_kb = Column(Integer, nullable=False, comment="Compressed payload size")
    latency_ms = Column(Integer, nullable=False)
    status = Column(String(50), nullable=False, comment="SUCCESS or FAILED")

    session = relationship("FederationSession", back_populates="logs")
    node = relationship("HospitalNodeRegistry", back_populates="logs")
