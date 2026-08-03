from sqlalchemy import Column, String, ForeignKey, DateTime, JSON, Text
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class SyntheticPatient(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "synthetic_patients"
    __table_args__ = {"comment": "Anonymized, synthetically generated patient demographic profiles"}

    patient_profile = Column(JSON, nullable=False, comment="Simulated patient EHR profile metadata")
    generator_seed = Column(String(50), nullable=True, comment="Seed used in generator algorithm")
    created_at = Column(DateTime(timezone=True), nullable=False, comment="Creation timestamp")

    events = relationship("SyntheticEvent", back_populates="synthetic_patient", cascade="all, delete-orphan")

class SyntheticEvent(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "synthetic_events"
    __table_args__ = {"comment": "Synthetically generated vital observations and clinical telemetry"}

    synthetic_patient_id = Column(ForeignKey("synthetic_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Synthetic patient reference")
    event_data = Column(JSON, nullable=False, comment="Simulated vital signs telemetry data")
    timestamp = Column(DateTime(timezone=True), index=True, nullable=False, comment="Simulation time of event occurrence")

    synthetic_patient = relationship("SyntheticPatient", back_populates="events")

class SimulationRun(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "synthetic_simulation_runs"
    __table_args__ = {"comment": "Runs generating patient cohorts or telemetry streams"}

    name = Column(String(100), nullable=False, comment="Name of the simulation scenario run")
    parameters = Column(JSON, default=dict, nullable=True, comment="Simulator hyperparameters")
    started_at = Column(DateTime(timezone=True), nullable=False, comment="Time simulation started")
    completed_at = Column(DateTime(timezone=True), nullable=True, comment="Time simulation completed")
