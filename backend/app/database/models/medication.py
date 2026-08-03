from sqlalchemy import Column, String, ForeignKey, DateTime, Double, Integer, Text
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class Medication(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "medications"
    __table_args__ = {"comment": "Catalog of available medical drug formulations"}

    ndc_code = Column(String(50), unique=True, index=True, nullable=False, comment="National Drug Code (NDC) standard identifier")
    name = Column(String(150), index=True, nullable=False, comment="Brand/Generic name")
    description = Column(Text, nullable=True, comment="Composition and medical indicators")

    orders = relationship("MedicationOrder", back_populates="medication", cascade="all, delete-orphan")

class MedicationOrder(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "medication_orders"
    __table_args__ = {"comment": "Physician-authorized drug prescriptions"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    medication_id = Column(ForeignKey("medications.id", ondelete="RESTRICT"), nullable=False, index=True, comment="Medication reference")
    prescriber_id = Column(ForeignKey("clinical_physicians.id", ondelete="SET NULL"), nullable=True, index=True, comment="Reference to the prescribing physician")
    start_date = Column(DateTime(timezone=True), nullable=False, comment="Prescription start date")
    end_date = Column(DateTime(timezone=True), nullable=True, comment="Prescription completion/expiry date")
    dosage = Column(String(100), nullable=False, comment="E.g. 500mg, 1 tablet")
    frequency = Column(String(100), nullable=False, comment="E.g. Daily, BID, PRN")
    status = Column(String(50), default="active", nullable=False, comment="E.g. active, completed, discontinued")

    patient = relationship("Patient", back_populates="medication_orders")
    medication = relationship("Medication", back_populates="orders")
    administrations = relationship("MedicationAdministration", back_populates="order", cascade="all, delete-orphan")
    adherences = relationship("MedicationAdherence", back_populates="order", cascade="all, delete-orphan")

class MedicationAdministration(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "medication_administrations"
    __table_args__ = {"comment": "EHR logs of administered drug doses"}

    order_id = Column(ForeignKey("medication_orders.id", ondelete="CASCADE"), nullable=False, index=True, comment="Medication order reference")
    administered_at = Column(DateTime(timezone=True), index=True, nullable=False, comment="Time the drug was administered")
    dose_administered = Column(String(50), nullable=False, comment="Administered quantity")
    status = Column(String(50), default="given", nullable=False, comment="E.g. given, refused, missed")

    order = relationship("MedicationOrder", back_populates="administrations")

class MedicationAdherence(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "medication_adherences"
    __table_args__ = {"comment": "Calculated patient medication adherence levels"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    order_id = Column(ForeignKey("medication_orders.id", ondelete="CASCADE"), nullable=False, index=True, comment="Medication order reference")
    adherence_rate = Column(Double, nullable=False, comment="Calculated adherence percentage value (0.0 - 1.0)")
    measured_date = Column(DateTime(timezone=True), nullable=False, comment="Date of evaluation")

    patient = relationship("Patient", back_populates="medication_adherences")
    order = relationship("MedicationOrder", back_populates="adherences")
