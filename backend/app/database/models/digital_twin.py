from sqlalchemy import Column, String, ForeignKey, DateTime, Integer, JSON, Double
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class DigitalTwin(Base, UUIDMixin, TimestampMixin):
    """
    Registry for active patient virtual models.
    """
    __tablename__ = "digital_twins"
    __table_args__ = {"comment": "Clinical Digital Twin active registrations"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), unique=True, nullable=False, index=True, comment="Patient reference")
    status = Column(String(50), default="ACTIVE", nullable=False, comment="E.g. ACTIVE, DORMANT, DISCONNECTED")
    version = Column(Integer, default=1, nullable=False, comment="Version counter")

    patient = relationship("Patient", back_populates="digital_twin")
    states = relationship("TwinState", back_populates="twin", cascade="all, delete-orphan")
    snapshots = relationship("TwinSnapshot", back_populates="twin", cascade="all, delete-orphan")
    history = relationship("TwinHistory", back_populates="twin", cascade="all, delete-orphan")
    forecasts = relationship("TwinForecast", back_populates="twin", cascade="all, delete-orphan")
    simulations = relationship("TwinSimulation", back_populates="twin", cascade="all, delete-orphan")
    sync_logs = relationship("TwinSynchronizationLog", back_populates="twin", cascade="all, delete-orphan")
    evaluation_metrics = relationship("TwinEvaluationMetric", back_populates="twin", cascade="all, delete-orphan")


class TwinState(Base, UUIDMixin, TimestampMixin):
    """
    Active physiological vector and clinical stability indicators.
    """
    __tablename__ = "twin_states"
    __table_args__ = {"comment": "Latest synchronized physiological vector states"}

    twin_id = Column(ForeignKey("digital_twins.id", ondelete="CASCADE"), nullable=False, index=True)
    state_variables = Column(JSON, nullable=False, comment="Latest synchronized EHR metrics, wear-sensor streams, CKG contexts")
    physiological_stability = Column(Double, default=1.0, nullable=False, comment="Estimated stability score (0.0 to 1.0)")
    medication_adherence = Column(Double, default=1.0, nullable=False, comment="Calculated medication compliance index")
    lifestyle_status = Column(String(100), nullable=True, comment="E.g. active, sedentary, sleep-deprived")
    clinical_confidence = Column(Double, default=1.0, nullable=False, comment="SNN prediction confidence index")

    twin = relationship("DigitalTwin", back_populates="states")


class TwinSnapshot(Base, UUIDMixin, TimestampMixin):
    """
    Checkpoint backups of virtual patient states.
    """
    __tablename__ = "twin_snapshots"
    __table_args__ = {"comment": "Saved checkpoints of digital twin states"}

    twin_id = Column(ForeignKey("digital_twins.id", ondelete="CASCADE"), nullable=False, index=True)
    snapshot_name = Column(String(150), nullable=False, comment="Descriptive name")
    state_variables = Column(JSON, nullable=False, comment="Serialized state vectors")

    twin = relationship("DigitalTwin", back_populates="snapshots")


class TwinHistory(Base, UUIDMixin, TimestampMixin):
    """
    Chronological series logs for replay.
    """
    __tablename__ = "twin_history"
    __table_args__ = {"comment": "Chronological tracking of state updates"}

    twin_id = Column(ForeignKey("digital_twins.id", ondelete="CASCADE"), nullable=False, index=True)
    state_variables = Column(JSON, nullable=False)
    recorded_at = Column(DateTime(timezone=True), nullable=False)

    twin = relationship("DigitalTwin", back_populates="history")


class TwinForecast(Base, UUIDMixin, TimestampMixin):
    """
    Trajectory risk predictions and confidence bounds.
    """
    __tablename__ = "twin_forecasts"
    __table_args__ = {"comment": "Forecasted readmission trajectories"}

    twin_id = Column(ForeignKey("digital_twins.id", ondelete="CASCADE"), nullable=False, index=True)
    forecasted_trajectory = Column(JSON, nullable=False, comment="Timeline projection of readmission risk scores")
    confidence_lower = Column(Double, nullable=False)
    confidence_upper = Column(Double, nullable=False)
    horizon_days = Column(Integer, default=30, nullable=False)

    twin = relationship("DigitalTwin", back_populates="forecasts")


class TwinSimulation(Base, UUIDMixin, TimestampMixin):
    """
    Simulated clinical scenario interventions and estimated risk changes.
    """
    __tablename__ = "twin_simulations"
    __table_args__ = {"comment": "Scenario analysis intervention outcome records"}

    twin_id = Column(ForeignKey("digital_twins.id", ondelete="CASCADE"), nullable=False, index=True)
    intervention_type = Column(String(100), nullable=False, comment="E.g. MEDICATION_ADHERENCE, DELAYED_FOLLOWUP")
    simulated_variables = Column(JSON, nullable=False, comment="Intervention inputs")
    baseline_risk = Column(Double, nullable=False)
    simulated_risk = Column(Double, nullable=False)
    risk_reduction = Column(Double, nullable=False)
    outcome_probability = Column(Double, nullable=False, comment="Likelihood of achieving target outcome")

    twin = relationship("DigitalTwin", back_populates="simulations")


class TwinSynchronizationLog(Base, UUIDMixin, TimestampMixin):
    """
    Telemetry pipeline execution logs and synchronization latencies.
    """
    __tablename__ = "twin_sync_logs"
    __table_args__ = {"comment": "Ingestion logs for digital twin data refresh cycles"}

    twin_id = Column(ForeignKey("digital_twins.id", ondelete="CASCADE"), nullable=False, index=True)
    sync_source = Column(String(100), nullable=False, comment="E.g. WEARABLE_SENSOR, TIMELINE_ENGINE")
    sync_status = Column(String(50), nullable=False, comment="E.g. SUCCESS, FAILED, CONFLICT")
    latency_ms = Column(Integer, nullable=False)
    message = Column(String(255), nullable=True)

    twin = relationship("DigitalTwin", back_populates="sync_logs")


class TwinEvaluationMetric(Base, UUIDMixin, TimestampMixin):
    """
    Research benchmark logs tracking twin drift, synchronization success, and forecasting accuracy.
    """
    __tablename__ = "twin_evaluation_metrics"
    __table_args__ = {"comment": "Digital Twin evaluation benchmark logs"}

    twin_id = Column(ForeignKey("digital_twins.id", ondelete="CASCADE"), nullable=False, index=True)
    drift_score = Column(Double, nullable=False, comment="Drift rate of simulated model from real EHR data")
    simulation_accuracy = Column(Double, nullable=False, comment="Validation rating")
    forecast_accuracy = Column(Double, nullable=False, comment="Projection accuracy index")
    sync_success_rate = Column(Double, nullable=False, comment="Data ingestion reliability")

    twin = relationship("DigitalTwin", back_populates="evaluation_metrics")
