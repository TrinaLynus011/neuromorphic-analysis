from sqlalchemy import Column, String, ForeignKey, DateTime, Integer, JSON, Double, Boolean, Text
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class SimulationSession(Base, UUIDMixin, TimestampMixin):
    """
    Logs active simulation runs and trial sessions in the digital twin laboratory.
    """
    __tablename__ = "simulation_sessions"
    __table_args__ = {"comment": "Registry for Digital Twin simulation runs"}

    patient_id = Column(String(100), index=True, nullable=True, comment="Patient identifier if individual simulation")
    name = Column(String(150), nullable=False, comment="Name of the simulation session")
    configuration_snapshot = Column(JSON, nullable=False, comment="Simulation settings and vital baselines")
    status = Column(String(50), default="COMPLETED", nullable=False)

    states = relationship("SimulatedTwinState", back_populates="session", cascade="all, delete-orphan")
    metrics = relationship("SimulationMetric", back_populates="session", cascade="all, delete-orphan")


class SimulatedTwinState(Base, UUIDMixin, TimestampMixin):
    """
    Logs individual time-series vital state snapshots during patient-level simulations.
    """
    __tablename__ = "simulation_twin_states"
    __table_args__ = {"comment": "Individual step state outputs for simulated twins"}

    session_id = Column(ForeignKey("simulation_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    step_index = Column(Integer, nullable=False, comment="Timeline offset step index")
    timestamp = Column(DateTime, nullable=False)
    vitals_snapshot = Column(JSON, nullable=False, comment="Simulated heart rate, SpO2, and temperature values")
    risk_score = Column(Double, nullable=False, comment="Model readmission probability output")

    session = relationship("SimulationSession", back_populates="states")


class ScenarioLibrary(Base, UUIDMixin, TimestampMixin):
    """
    Version-controlled scenario settings library (medication delays, poor adherence, sensor failure).
    """
    __tablename__ = "simulation_scenarios"
    __table_args__ = {"comment": "Version-controlled baseline scenarios"}

    name = Column(String(150), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    intervention_parameters = Column(JSON, nullable=False, comment="Vital drift and adherence overrides settings")


class VirtualTrial(Base, UUIDMixin, TimestampMixin):
    """
    Virtual Clinical Trial records comparing control vs treatment group trajectories.
    """
    __tablename__ = "simulation_virtual_trials"
    __table_args__ = {"comment": "Trial parameters and cohort sizing"}

    name = Column(String(150), nullable=False)
    protocol_description = Column(Text, nullable=True)
    control_cohort_size = Column(Integer, nullable=False)
    treatment_cohort_size = Column(Integer, nullable=False)
    trial_metrics = Column(JSON, nullable=True, comment="Statistical outcomes (ATE, confidence bounds)")

    evidence_reports = relationship("EvidenceReport", back_populates="trial", cascade="all, delete-orphan")


class SimulationMetric(Base, UUIDMixin, TimestampMixin):
    """
    Simulation fidelity, prediction accuracy, and trajectory similarity measurements.
    """
    __tablename__ = "simulation_metrics"
    __table_args__ = {"comment": "Validation metrics of simulated trajectories"}

    session_id = Column(ForeignKey("simulation_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    twin_fidelity = Column(Double, nullable=False, comment="Trajectory deviation indicator")
    trajectory_similarity = Column(Double, nullable=False, comment="Dynamic Time Warping (DTW) similarity")
    prediction_accuracy = Column(Double, nullable=False, comment="Accuracy relative to actual outcomes")
    state_consistency = Column(Double, nullable=False, comment="Physiological consistency rating")

    session = relationship("SimulationSession", back_populates="metrics")


class EvidenceReport(Base, UUIDMixin, TimestampMixin):
    """
    Scientific evidence reports generated from virtual clinical trials.
    """
    __tablename__ = "simulation_evidence_reports"
    __table_args__ = {"comment": "Scientific evidence summary registries"}

    trial_id = Column(ForeignKey("simulation_virtual_trials.id", ondelete="CASCADE"), nullable=False, index=True)
    report_name = Column(String(150), nullable=False)
    evidence_data = Column(JSON, nullable=False, comment="ATE results, publication tables, and text summaries")

    trial = relationship("VirtualTrial", back_populates="evidence_reports")
