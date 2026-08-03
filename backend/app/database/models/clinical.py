from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Text, Date
from sqlalchemy.orm import relationship, relationship as sa_relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin, SoftDeleteMixin, VersionMixin

class Hospital(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "clinical_hospitals"
    __table_args__ = {"comment": "Physical healthcare institutions in the care network"}

    name = Column(String(100), unique=True, index=True, nullable=False, comment="Name of the hospital")
    address = Column(String(255), nullable=False, comment="Physical street address")

    departments = relationship("Department", back_populates="hospital", cascade="all, delete-orphan")
    admissions = relationship("Admission", back_populates="hospital")

class Department(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "clinical_departments"
    __table_args__ = {"comment": "Specialized hospital departments (e.g. ICU, Cardiology)"}

    hospital_id = Column(ForeignKey("clinical_hospitals.id", ondelete="CASCADE"), nullable=False, index=True, comment="Hospital reference")
    name = Column(String(100), nullable=False, comment="Name of the department")

    hospital = relationship("Hospital", back_populates="departments")
    care_teams = relationship("CareTeam", back_populates="department", cascade="all, delete-orphan")
    admissions = relationship("Admission", back_populates="department")

class PrimaryPhysician(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "clinical_physicians"
    __table_args__ = {"comment": "Primary physicians authorizing patient discharge decisions"}

    name = Column(String(100), nullable=False, comment="Full name of the physician")
    license_number = Column(String(50), unique=True, index=True, nullable=False, comment="Medical license registration ID")
    contact_number = Column(String(20), nullable=True, comment="Physician contact phone number")

    patients = relationship("Patient", back_populates="primary_physician")

class CareTeam(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "clinical_care_teams"
    __table_args__ = {"comment": "Assigned care teams responsible for patient monitoring"}

    department_id = Column(ForeignKey("clinical_departments.id", ondelete="CASCADE"), nullable=False, index=True, comment="Department reference")
    name = Column(String(100), nullable=False, comment="Name/identifier of the care team")

    department = relationship("Department", back_populates="care_teams")
    admissions = relationship("Admission", back_populates="care_team")

class Patient(Base, UUIDMixin, TimestampMixin, SoftDeleteMixin, VersionMixin):
    __tablename__ = "clinical_patients"
    __table_args__ = {"comment": "Core patient demographic records"}

    patient_id = Column(String(50), unique=True, index=True, nullable=False, comment="Unique hospital-wide clinical patient identifier")
    name = Column(String(100), nullable=False, comment="Encrypted patient name (HIPAA recommendation)")
    age = Column(Integer, nullable=False, comment="Patient age in years")
    gender = Column(String(20), nullable=False, comment="Patient biological gender")
    date_of_birth = Column(Date, nullable=False, comment="Date of birth")
    encrypted_ssn = Column(String(255), nullable=True, comment="Encrypted Social Security Number")
    primary_physician_id = Column(ForeignKey("clinical_physicians.id", ondelete="SET NULL"), nullable=True, index=True, comment="Reference to the primary care physician")

    primary_physician = relationship("PrimaryPhysician", back_populates="patients")
    emergency_contacts = relationship("EmergencyContact", back_populates="patient", cascade="all, delete-orphan")
    admissions = relationship("Admission", back_populates="patient", cascade="all, delete-orphan")

    # Time-series vitals relations
    heart_rates = relationship("HeartRate", back_populates="patient", cascade="all, delete-orphan")
    blood_pressures = relationship("BloodPressure", back_populates="patient", cascade="all, delete-orphan")
    respirations = relationship("Respiration", back_populates="patient", cascade="all, delete-orphan")
    temperatures = relationship("Temperature", back_populates="patient", cascade="all, delete-orphan")
    weights = relationship("Weight", back_populates="patient", cascade="all, delete-orphan")
    heights = relationship("Height", back_populates="patient", cascade="all, delete-orphan")
    bmis = relationship("BMI", back_populates="patient", cascade="all, delete-orphan")
    oxygen_saturations = relationship("OxygenSaturation", back_populates="patient", cascade="all, delete-orphan")
    glucoses = relationship("Glucose", back_populates="patient", cascade="all, delete-orphan")

    # Other clinical records
    diagnoses = relationship("Diagnosis", back_populates="patient", cascade="all, delete-orphan")
    conditions = relationship("Condition", back_populates="patient", cascade="all, delete-orphan")
    allergies = relationship("Allergy", back_populates="patient", cascade="all, delete-orphan")
    procedures = relationship("Procedure", back_populates="patient", cascade="all, delete-orphan")
    previous_admissions = relationship("PreviousAdmission", back_populates="patient", cascade="all, delete-orphan")
    medication_orders = relationship("MedicationOrder", back_populates="patient", cascade="all, delete-orphan")
    medication_adherences = relationship("MedicationAdherence", back_populates="patient", cascade="all, delete-orphan")
    appointments = relationship("Appointment", back_populates="patient", cascade="all, delete-orphan")
    activity_logs = relationship("ActivityLog", back_populates="patient", cascade="all, delete-orphan")
    sleep_logs = relationship("SleepLog", back_populates="patient", cascade="all, delete-orphan")
    nutrition_logs = relationship("NutritionLog", back_populates="patient", cascade="all, delete-orphan")
    wearable_devices = relationship("WearableDevice", back_populates="patient", cascade="all, delete-orphan")
    edge_devices = relationship("EdgeDevice", back_populates="patient", cascade="all, delete-orphan")
    consent_records = relationship("ConsentRecord", back_populates="patient", cascade="all, delete-orphan")
    events = relationship("PatientEvent", back_populates="patient", cascade="all, delete-orphan")
    predictions = relationship("RiskPrediction", back_populates="patient", cascade="all, delete-orphan")

    # Future Modules
    digital_twin = relationship("DigitalTwin", uselist=False, back_populates="patient", cascade="all, delete-orphan")
    neuromorphic_state = relationship("NeuromorphicState", back_populates="patient", cascade="all, delete-orphan")

class EmergencyContact(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "clinical_emergency_contacts"
    __table_args__ = {"comment": "Emergency contact registry linked to patients"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    name = Column(String(100), nullable=False, comment="Contact name")
    relationship = Column(String(50), nullable=False, comment="E.g. spouse, child, guardian")
    phone = Column(String(20), nullable=False, comment="Contact phone number")

    patient = sa_relationship("Patient", back_populates="emergency_contacts")

class Admission(Base, UUIDMixin, TimestampMixin, VersionMixin):
    __tablename__ = "clinical_admissions"
    __table_args__ = {"comment": "Inpatient admission encounters"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    hospital_id = Column(ForeignKey("clinical_hospitals.id", ondelete="RESTRICT"), nullable=False, index=True, comment="Hospital reference")
    department_id = Column(ForeignKey("clinical_departments.id", ondelete="RESTRICT"), nullable=False, index=True, comment="Department reference")
    care_team_id = Column(ForeignKey("clinical_care_teams.id", ondelete="SET NULL"), nullable=True, index=True, comment="Care team reference")
    admit_date = Column(DateTime(timezone=True), nullable=False, comment="Date and time of admission")
    reason = Column(Text, nullable=False, comment="Primary symptoms or clinical reasons for admission")
    status = Column(String(50), default="active", nullable=False, comment="E.g. active, discharged")

    patient = relationship("Patient", back_populates="admissions")
    hospital = relationship("Hospital", back_populates="admissions")
    department = relationship("Department", back_populates="admissions")
    care_team = relationship("CareTeam", back_populates="admissions")
    discharge = relationship("Discharge", uselist=False, back_populates="admission", cascade="all, delete-orphan")
    diagnoses = relationship("Diagnosis", back_populates="admission")
    procedures = relationship("Procedure", back_populates="admission")

class Discharge(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "clinical_discharges"
    __table_args__ = {"comment": "Patient discharge records completing admissions"}

    admission_id = Column(ForeignKey("clinical_admissions.id", ondelete="CASCADE"), unique=True, nullable=False, index=True, comment="Admission reference")
    discharge_date = Column(DateTime(timezone=True), nullable=False, comment="Date and time of discharge")
    diagnosis_at_discharge = Column(Text, nullable=False, comment="Final discharge diagnosis summary")
    status = Column(String(50), default="discharged", nullable=False, comment="E.g. discharged, transferred")

    admission = relationship("Admission", back_populates="discharge")
