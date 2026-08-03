from sqlalchemy import Column, String, ForeignKey, DateTime, Integer, JSON, Double, Boolean, Text
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class TrustPolicy(Base, UUIDMixin, TimestampMixin):
    """
    Configurable Zero Trust, safety, and compliance policies.
    """
    __tablename__ = "trust_policies"
    __table_args__ = {"comment": "Zero Trust and clinical safety policy registries"}

    policy_name = Column(String(100), unique=True, nullable=False)
    policy_type = Column(String(50), nullable=False, comment="ZERO_TRUST, CLINICAL_SAFETY, PRIVACY, COMPLIANCE")
    description = Column(String(255), nullable=True)
    policy_rules = Column(JSON, nullable=False, comment="Rule parameters and evaluation logic")
    is_active = Column(Boolean, default=True, nullable=False)


class ConsentRecord(Base, UUIDMixin, TimestampMixin):
    """
    Patient consent registries defining permissions for clinical analysis and research.
    """
    __tablename__ = "trust_consent_records"
    __table_args__ = {"comment": "Registry of active patient data sharing consent options"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    consent_type = Column(String(50), nullable=False, comment="RESEARCH, SHARING, TREATMENT, TELEMEDICINE")
    status = Column(String(50), default="GRANTED", nullable=False, comment="GRANTED, REVOKED, PENDING")
    granted_at = Column(DateTime(timezone=True), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    ip_address = Column(String(45), nullable=True, comment="IP Address used for verification")
    signature_proof = Column(String(255), nullable=True, comment="Cryptographic proof signature")

    patient = relationship("Patient", back_populates="consent_records")


class ComplianceMapping(Base, UUIDMixin, TimestampMixin):
    """
    Control mappings aligning NeuCareFlow database/API logic with healthcare regulations.
    """
    __tablename__ = "trust_compliance_mappings"
    __table_args__ = {"comment": "Compliance alignment checkpoints for audits"}

    standard_name = Column(String(50), nullable=False, comment="HIPAA, GDPR, ISO27001, NIST_AI_RMF, EU_AI_ACT")
    requirement_id = Column(String(50), nullable=False, index=True)
    requirement_description = Column(Text, nullable=False)
    status = Column(String(50), default="COMPLIANT", nullable=False, comment="COMPLIANT, NON_COMPLIANT, PARTIAL")
    control_implementation = Column(Text, nullable=True, comment="Details of implemented technical checks")
    last_assessed_at = Column(DateTime(timezone=True), nullable=False)


class GovernanceHistory(Base, UUIDMixin, TimestampMixin):
    """
    Auditing registry tracking prediction models version controls and lifecycle approvals.
    """
    __tablename__ = "trust_governance_history"
    __table_args__ = {"comment": "Audit timeline of clinical model approvals and lifecycle changes"}

    model_id = Column(ForeignKey("prediction_models.id", ondelete="CASCADE"), nullable=True, index=True, comment="Model reference")
    action = Column(String(100), nullable=False, comment="TRAINING, VALIDATION, APPROVAL, ROLLBACK, DEPLOYMENT")
    performed_by = Column(String(100), nullable=False, comment="Operator/User identifier")
    status = Column(String(50), nullable=False, comment="SUCCESS, FAILED, PENDING")
    details = Column(JSON, nullable=True, comment="Metadata about dataset/feature lineage and test runs")
    timestamp = Column(DateTime(timezone=True), nullable=False)

    model = relationship("PredictionModel", back_populates="governance_history")


class TrustMetric(Base, UUIDMixin, TimestampMixin):
    """
    Aggregated telemetry of trust metrics calculated on the platform.
    """
    __tablename__ = "trust_metrics"
    __table_args__ = {"comment": "Aggregated clinical trust scores"}

    security_score = Column(Double, default=100.0, nullable=False)
    privacy_score = Column(Double, default=100.0, nullable=False)
    stability_score = Column(Double, default=100.0, nullable=False)
    explainability_score = Column(Double, default=100.0, nullable=False)
    audit_score = Column(Double, default=100.0, nullable=False)
    compliance_score = Column(Double, default=100.0, nullable=False)
    data_quality_score = Column(Double, default=100.0, nullable=False)
    reliability_score = Column(Double, default=100.0, nullable=False)
    overall_trust_score = Column(Double, default=100.0, nullable=False)
    computed_at = Column(DateTime(timezone=True), nullable=False)
