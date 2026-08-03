from sqlalchemy import Column, String, ForeignKey, DateTime, Double, Text
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class LabTest(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "lab_tests"
    __table_args__ = {"comment": "Catalog of available clinical laboratory tests"}

    code = Column(String(50), unique=True, index=True, nullable=False, comment="LOINC lab code")
    name = Column(String(100), nullable=False, comment="Name of the test")
    department = Column(String(100), nullable=True, comment="E.g. Chemistry, Hematology")

    results = relationship("LabResult", back_populates="test", cascade="all, delete-orphan")
    reference_ranges = relationship("ReferenceRange", back_populates="test", cascade="all, delete-orphan")

class ReferenceRange(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "lab_reference_ranges"
    __table_args__ = {"comment": "Normal reference ranges for test results"}

    lab_test_id = Column(ForeignKey("lab_tests.id", ondelete="CASCADE"), nullable=False, index=True, comment="Lab test reference")
    gender = Column(String(20), nullable=True, comment="Optional demographic limit: Male, Female, or None")
    min_value = Column(Double, nullable=True, comment="Minimum normal boundary value")
    max_value = Column(Double, nullable=True, comment="Maximum normal boundary value")
    age_min = Column(Double, nullable=True, comment="Minimum age in years")
    age_max = Column(Double, nullable=True, comment="Maximum age in years")

    test = relationship("LabTest", back_populates="reference_ranges")
    results = relationship("LabResult", back_populates="reference_range")

class LabResult(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "lab_results"
    __table_args__ = {"comment": "Documented outcomes of clinical laboratory tests"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    lab_test_id = Column(ForeignKey("lab_tests.id", ondelete="RESTRICT"), nullable=False, index=True, comment="Lab test reference")
    reference_range_id = Column(ForeignKey("lab_reference_ranges.id", ondelete="SET NULL"), nullable=True, index=True, comment="Reference range used")
    value = Column(String(50), nullable=False, comment="Raw text result value (e.g. positive, 134)")
    numeric_value = Column(Double, nullable=True, comment="Optional numeric representation for charting")
    unit = Column(String(20), nullable=True, comment="Measurement unit, e.g. mg/dL, g/L")
    status = Column(String(50), nullable=False, comment="Result class: normal, abnormal, critical")
    recorded_at = Column(DateTime(timezone=True), index=True, nullable=False, comment="Time the lab test was recorded")

    test = relationship("LabTest", back_populates="results")
    reference_range = relationship("ReferenceRange", back_populates="results")
