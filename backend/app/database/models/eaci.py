from sqlalchemy import Column, String, ForeignKey, DateTime, Integer, JSON, Double, Boolean
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class EaciInferenceSession(Base, UUIDMixin, TimestampMixin):
    """
    Session context for asynchronous event-based clinical evaluations.
    """
    __tablename__ = "eaci_inference_sessions"
    __table_args__ = {"comment": "EACI adaptive inference sessions"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    status = Column(String(50), default="ACTIVE", nullable=False, comment="E.g. ACTIVE, CLOSED")

    executions = relationship("EaciExecutionHistory", back_populates="session", cascade="all, delete-orphan")
    energy_metrics = relationship("EaciEnergyMetric", back_populates="session", cascade="all, delete-orphan")
    latency_metrics = relationship("EaciLatencyMetric", back_populates="session", cascade="all, delete-orphan")


class EaciExecutionHistory(Base, UUIDMixin, TimestampMixin):
    """
    Logs of executed model inferences, chosen backends, and scores.
    """
    __tablename__ = "eaci_execution_history"
    __table_args__ = {"comment": "EACI backend execution routing history"}

    session_id = Column(ForeignKey("eaci_inference_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    event_type = Column(String(100), nullable=False, comment="E.g. VITALS_HR, MEDICATION_COMPLIANCE")
    selected_backend = Column(String(50), nullable=False, comment="E.g. SNN, TRANSFORMER, LSTM, CLASSICAL_ML")
    latency_ms = Column(Double, nullable=False)
    energy_microjoules = Column(Double, nullable=False)
    prediction_output = Column(JSON, nullable=False, comment="Model classification or value output")
    confidence = Column(Double, default=1.0, nullable=False)

    session = relationship("EaciInferenceSession", back_populates="executions")


class EaciBackendRegistry(Base, UUIDMixin, TimestampMixin):
    """
    Configurable status of SNN, Transformer, LSTM, and Classical ML backends.
    """
    __tablename__ = "eaci_backend_registries"
    __table_args__ = {"comment": "Catalog of available execution models"}

    backend_name = Column(String(100), unique=True, nullable=False)
    is_available = Column(Boolean, default=True, nullable=False)
    avg_latency_ms = Column(Double, default=0.0, nullable=False)
    avg_energy_microjoules = Column(Double, default=0.0, nullable=False)
    accuracy_rating = Column(Double, default=1.0, nullable=False)


class EaciEnergyMetric(Base, UUIDMixin, TimestampMixin):
    """
    Simulated energy footprint profiles.
    """
    __tablename__ = "eaci_energy_metrics"
    __table_args__ = {"comment": "Energy consumption log metrics"}

    session_id = Column(ForeignKey("eaci_inference_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    estimated_cpu_watts = Column(Double, nullable=False)
    estimated_neuromorphic_watts = Column(Double, nullable=False)
    total_energy_microjoules = Column(Double, nullable=False)

    session = relationship("EaciInferenceSession", back_populates="energy_metrics")


class EaciLatencyMetric(Base, UUIDMixin, TimestampMixin):
    """
    Routing and scheduler latency benchmarks.
    """
    __tablename__ = "eaci_latency_metrics"
    __table_args__ = {"comment": "Routing and execution latency benchmarks"}

    session_id = Column(ForeignKey("eaci_inference_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    routing_time_ms = Column(Double, nullable=False)
    execution_time_ms = Column(Double, nullable=False)
    total_latency_ms = Column(Double, nullable=False)

    session = relationship("EaciInferenceSession", back_populates="latency_metrics")


class EaciEventPriorityLog(Base, UUIDMixin, TimestampMixin):
    """
    Event prioritization rankings and severity thresholds.
    """
    __tablename__ = "eaci_event_priority_logs"
    __table_args__ = {"comment": "Prioritization logs for clinical event severity sorting"}

    event_type = Column(String(100), nullable=False)
    raw_severity = Column(Double, nullable=False)
    calculated_priority = Column(Double, nullable=False)
    reason = Column(String(255), nullable=True)
