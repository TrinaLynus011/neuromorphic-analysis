from sqlalchemy import Column, String, ForeignKey, DateTime, Text, Date
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class Diagnosis(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "history_diagnoses"
    __table_args__ = {"comment": "Diagnoses documented during clinical encounters"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    admission_id = Column(ForeignKey("clinical_admissions.id", ondelete="SET NULL"), nullable=True, index=True, comment="Encounter/Admission reference")
    icd_code = Column(String(20), nullable=False, index=True, comment="ICD-10 clinical diagnostic code")
    description = Column(String(255), nullable=False, comment="Diagnostic summary description")
    diagnosed_date = Column(Date, nullable=False, comment="Date diagnosis was rendered")

    patient = relationship("Patient", back_populates="diagnoses")
    admission = relationship("Admission", back_populates="diagnoses")

class Condition(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "history_conditions"
    __table_args__ = {"comment": "Long-term patient medical conditions"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    code = Column(String(20), nullable=False, index=True, comment="Clinical system code (SNOMED / ICD)")
    description = Column(String(255), nullable=False, comment="Condition description")
    status = Column(String(50), default="active", nullable=False, comment="E.g. active, resolved, relapse")
    onset_date = Column(Date, nullable=True, comment="Date condition was first recognized")

    patient = relationship("Patient", back_populates="conditions")

class Allergy(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "history_allergies"
    __table_args__ = {"comment": "Patient allergy profiles"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    allergen = Column(String(100), nullable=False, index=True, comment="Substance causing allergic response")
    severity = Column(String(50), nullable=False, comment="E.g. mild, moderate, severe, anaphylactic")
    reaction = Column(String(255), nullable=True, comment="Symptomatic response description")
    diagnosed_date = Column(Date, nullable=True, comment="Date allergy was verified")

    patient = relationship("Patient", back_populates="allergies")

class Procedure(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "history_procedures"
    __table_args__ = {"comment": "Surgical or clinical procedures performed on patients"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    admission_id = Column(ForeignKey("clinical_admissions.id", ondelete="SET NULL"), nullable=True, index=True, comment="Encounter/Admission reference")
    code = Column(String(20), nullable=False, index=True, comment="CPT / ICD-9 procedure code")
    description = Column(String(255), nullable=False, comment="Description of the procedure")
    performed_date = Column(Date, nullable=False, comment="Date procedure was performed")

    patient = relationship("Patient", back_populates="procedures")
    admission = relationship("Admission", back_populates="procedures")

class PreviousAdmission(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "history_previous_admissions"
    __table_args__ = {"comment": "Historical patient admissions occurring outside the active hospital network"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    facility_name = Column(String(100), nullable=False, comment="Name of the hospital facility")
    admit_date = Column(Date, nullable=False, comment="Admission date")
    discharge_date = Column(Date, nullable=False, comment="Discharge date")
    primary_diagnosis = Column(String(255), nullable=False, comment="Primary diagnosis rendering admission")

    patient = relationship("Patient", back_populates="previous_admissions")
