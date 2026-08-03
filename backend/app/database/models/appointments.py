from sqlalchemy import Column, String, ForeignKey, DateTime, Integer, Text
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class Appointment(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "appointments"
    __table_args__ = {"comment": "Scheduled patient visits"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    physician_id = Column(ForeignKey("clinical_physicians.id", ondelete="RESTRICT"), nullable=False, index=True, comment="Physician reference")
    department_id = Column(ForeignKey("clinical_departments.id", ondelete="RESTRICT"), nullable=False, index=True, comment="Department reference")
    scheduled_time = Column(DateTime(timezone=True), index=True, nullable=False, comment="Date and time of visit")
    status = Column(String(50), default="scheduled", nullable=False, comment="E.g. scheduled, completed, cancelled, no-show")

    patient = relationship("Patient", back_populates="appointments")
    follow_up = relationship("FollowUp", uselist=False, back_populates="appointment", cascade="all, delete-orphan")
    telemedicine_session = relationship("TelemedicineSession", uselist=False, back_populates="appointment", cascade="all, delete-orphan")

class FollowUp(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "appointments_follow_ups"
    __table_args__ = {"comment": "Post-discharge clinical follow-ups"}

    appointment_id = Column(ForeignKey("appointments.id", ondelete="CASCADE"), unique=True, nullable=False, index=True, comment="Appointment reference")
    days_after_discharge = Column(Integer, nullable=False, comment="Target intervals after discharge date (e.g. 7 days, 30 days)")
    scheduled_date = Column(DateTime(timezone=True), nullable=False, comment="Target follow-up date")
    completed_date = Column(DateTime(timezone=True), nullable=True, comment="Actual completion date")
    status = Column(String(50), default="pending", nullable=False, comment="E.g. pending, completed, overdue")

    appointment = relationship("Appointment", back_populates="follow_up")

class TelemedicineSession(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "appointments_telemedicine"
    __table_args__ = {"comment": "Virtual telemedicine connections"}

    appointment_id = Column(ForeignKey("appointments.id", ondelete="CASCADE"), unique=True, nullable=False, index=True, comment="Appointment reference")
    video_room_url = Column(String(255), nullable=False, comment="Virtual connection url string")
    duration_seconds = Column(Integer, nullable=True, comment="Total active connection time")
    connection_quality = Column(String(50), nullable=True, comment="Signal quality metrics, e.g. good, unstable")

    appointment = relationship("Appointment", back_populates="telemedicine_session")
