from sqlalchemy import Column, String, ForeignKey, DateTime, Integer, JSON
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class EventType(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "event_types"
    __table_args__ = {"comment": "Registry of system and clinical event categories"}

    name = Column(String(50), unique=True, index=True, nullable=False, comment="E.g. ADMISSION, INFERENCE, VITALS_ALERT")
    description = Column(String(255), nullable=True, comment="Event category description")

    events = relationship("PatientEvent", back_populates="event_type")

class EventSeverity(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "event_severities"
    __table_args__ = {"comment": "Clinical/Operational severity thresholds"}

    name = Column(String(50), unique=True, index=True, nullable=False, comment="E.g. INFO, WARNING, CRITICAL")
    level = Column(Integer, unique=True, nullable=False, comment="Numeric level representing priority scale")

    events = relationship("PatientEvent", back_populates="severity")

class EventSource(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "event_sources"
    __table_args__ = {"comment": "Sources publishing streams to the platform"}

    name = Column(String(50), unique=True, index=True, nullable=False, comment="E.g. EHR_SYSTEM, WEARABLE_SENSOR, AI_MODEL")
    description = Column(String(255), nullable=True, comment="Description of event publisher")

    events = relationship("PatientEvent", back_populates="source")

class PatientEvent(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "patient_events"
    __table_args__ = {"comment": "Core asynchronous patient event log table"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    event_type_id = Column(ForeignKey("event_types.id", ondelete="RESTRICT"), nullable=False, index=True, comment="Event type reference")
    severity_id = Column(ForeignKey("event_severities.id", ondelete="RESTRICT"), nullable=False, index=True, comment="Severity level reference")
    source_id = Column(ForeignKey("event_sources.id", ondelete="RESTRICT"), nullable=False, index=True, comment="Source context reference")
    payload = Column(JSON, nullable=True, comment="Flexible JSON metadata containing telemetry/alert details")

    patient = relationship("Patient", back_populates="events")
    event_type = relationship("EventType", back_populates="events")
    severity = relationship("EventSeverity", back_populates="events")
    source = relationship("EventSource", back_populates="events")
