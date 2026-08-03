from sqlalchemy import Column, String, ForeignKey, DateTime, Double, Integer
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class HeartRate(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "vitals_heart_rate"
    __table_args__ = {"comment": "Heart rate logs (beats per minute)"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    value = Column(Integer, nullable=False, comment="Heart rate value in BPM")
    recorded_at = Column(DateTime(timezone=True), index=True, nullable=False, comment="Timestamp of physiological recording")

    patient = relationship("Patient", back_populates="heart_rates")

class BloodPressure(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "vitals_blood_pressure"
    __table_args__ = {"comment": "Systolic and diastolic blood pressure logs (mmHg)"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    systolic = Column(Integer, nullable=False, comment="Systolic blood pressure in mmHg")
    diastolic = Column(Integer, nullable=False, comment="Diastolic blood pressure in mmHg")
    recorded_at = Column(DateTime(timezone=True), index=True, nullable=False, comment="Timestamp of physiological recording")

    patient = relationship("Patient", back_populates="blood_pressures")

class Respiration(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "vitals_respiration"
    __table_args__ = {"comment": "Respiration rate logs (breaths per minute)"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    value = Column(Integer, nullable=False, comment="Respiration rate in BPM")
    recorded_at = Column(DateTime(timezone=True), index=True, nullable=False, comment="Timestamp of physiological recording")

    patient = relationship("Patient", back_populates="respirations")

class Temperature(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "vitals_temperature"
    __table_args__ = {"comment": "Body temperature logs (degrees Celsius)"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    value = Column(Double, nullable=False, comment="Body temperature value")
    recorded_at = Column(DateTime(timezone=True), index=True, nullable=False, comment="Timestamp of physiological recording")

    patient = relationship("Patient", back_populates="temperatures")

class Weight(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "vitals_weight"
    __table_args__ = {"comment": "Body weight logs (kilograms)"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    value = Column(Double, nullable=False, comment="Weight in kilograms")
    recorded_at = Column(DateTime(timezone=True), index=True, nullable=False, comment="Timestamp of physiological recording")

    patient = relationship("Patient", back_populates="weights")

class Height(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "vitals_height"
    __table_args__ = {"comment": "Height logs (centimeters)"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    value = Column(Double, nullable=False, comment="Height in centimeters")
    recorded_at = Column(DateTime(timezone=True), index=True, nullable=False, comment="Timestamp of physiological recording")

    patient = relationship("Patient", back_populates="heights")

class BMI(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "vitals_bmi"
    __table_args__ = {"comment": "Calculated Body Mass Index logs"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    value = Column(Double, nullable=False, comment="Calculated BMI value")
    recorded_at = Column(DateTime(timezone=True), index=True, nullable=False, comment="Timestamp of physiological recording")

    patient = relationship("Patient", back_populates="bmis")

class OxygenSaturation(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "vitals_oxygen_saturation"
    __table_args__ = {"comment": "Oxygen saturation (SpO2) logs (%)"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    value = Column(Double, nullable=False, comment="SpO2 percentage value")
    recorded_at = Column(DateTime(timezone=True), index=True, nullable=False, comment="Timestamp of physiological recording")

    patient = relationship("Patient", back_populates="oxygen_saturations")

class Glucose(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "vitals_glucose"
    __table_args__ = {"comment": "Blood glucose logs (mg/dL)"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    value = Column(Double, nullable=False, comment="Blood glucose concentration")
    context = Column(String(50), nullable=True, comment="Context of log, e.g. fasting, postprandial")
    recorded_at = Column(DateTime(timezone=True), index=True, nullable=False, comment="Timestamp of physiological recording")

    patient = relationship("Patient", back_populates="glucoses")
