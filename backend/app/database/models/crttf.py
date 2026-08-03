from sqlalchemy import Column, String, ForeignKey, DateTime, Integer, JSON, Double, Boolean, Text
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class CommercializationRegistry(Base, UUIDMixin, TimestampMixin):
    """
    Top-level project registration mapping all commercialization strategies and TRL reports.
    """
    __tablename__ = "crttf_projects"
    __table_args__ = {"comment": "Registry for commercialization project listings"}

    title = Column(String(255), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(50), default="PLANNING", nullable=False, comment="PLANNING, INCUBATING, READY, LICENSED")

    trl_assessments = relationship("TRLAssessment", back_populates="project", cascade="all, delete-orphan")
    licensing_assets = relationship("LicensingAsset", back_populates="project", cascade="all, delete-orphan")
    partners = relationship("PartnerRecord", back_populates="project", cascade="all, delete-orphan")
    deployment_plans = relationship("DeploymentPlan", back_populates="project", cascade="all, delete-orphan")
    business_models = relationship("BusinessModel", back_populates="project", cascade="all, delete-orphan")


class TRLAssessment(Base, UUIDMixin, TimestampMixin):
    """
    Registry for Technology Readiness Level (TRL) assessments across clinical, operational, deployment, and scalability parameters.
    """
    __tablename__ = "crttf_trl_assessments"
    __table_args__ = {"comment": "TRL readiness scores and justifications"}

    project_id = Column(ForeignKey("crttf_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    trl_level = Column(Integer, nullable=False, comment="Scale 1 to 9")
    clinical_readiness = Column(String(100), nullable=False)
    operational_readiness = Column(String(100), nullable=False)
    deployment_readiness = Column(String(100), nullable=False)
    scalability_readiness = Column(String(100), nullable=False)
    justification = Column(Text, nullable=False)

    project = relationship("CommercializationRegistry", back_populates="trl_assessments")


class LicensingAsset(Base, UUIDMixin, TimestampMixin):
    """
    Tracks licensing options (academic, hospital, enterprise, OEM, API) and price points.
    """
    __tablename__ = "crttf_licensing_assets"
    __table_args__ = {"comment": "Licensing opportunities and price models"}

    project_id = Column(ForeignKey("crttf_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    license_type = Column(String(100), nullable=False, comment="ACADEMIC, HOSPITAL, ENTERPRISE, OEM, API")
    pricing_model = Column(String(100), nullable=False, comment="SUBSCRIPTION, PER_PATIENT, FLAT_RATE, ROYALTY")
    price_point = Column(String(100), nullable=False)
    terms = Column(Text, nullable=False)

    project = relationship("CommercializationRegistry", back_populates="licensing_assets")


class PartnerRecord(Base, UUIDMixin, TimestampMixin):
    """
    Database of potential hospital pilot sites, telehealth vendors, and neuromorphic chipmakers.
    """
    __tablename__ = "crttf_partners"
    __table_args__ = {"comment": "Registry of potential commercialization partners"}

    project_id = Column(ForeignKey("crttf_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    partner_type = Column(String(100), nullable=False, comment="CLINICAL_SITE, TELEHEALTH_VENDOR, CHIPMAKER, PAYER")
    contact_info = Column(String(255), nullable=True)
    engagement_status = Column(String(50), default="PROPOSED", nullable=False, comment="PROPOSED, CONTACTED, ACTIVE, COMPLETED")

    project = relationship("CommercializationRegistry", back_populates="partners")


class DeploymentPlan(Base, UUIDMixin, TimestampMixin):
    """
    Pilot, hybrid, and edge rollout blueprints.
    """
    __tablename__ = "crttf_deployment_plans"
    __table_args__ = {"comment": "Rollout deployment blueprints"}

    project_id = Column(ForeignKey("crttf_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    tier = Column(String(100), nullable=False, comment="PILOT, ROLLOUT, REGIONAL, CLOUD, EDGE")
    infrastructure = Column(String(255), nullable=False, comment="E.g. On-Premises Hyper-V, AWS Hybrid, Loihi Edge")
    timeline_steps = Column(JSON, nullable=False, comment="Milestones sequence details")
    readiness_checklist = Column(JSON, nullable=False, comment="Boolean checks for deployment steps")

    project = relationship("CommercializationRegistry", back_populates="deployment_plans")


class BusinessModel(Base, UUIDMixin, TimestampMixin):
    """
    Canvas snapshots tracking cost structures, revenue streams, and value propositions.
    """
    __tablename__ = "crttf_business_models"
    __table_args__ = {"comment": "Business Model Canvas configurations"}

    project_id = Column(ForeignKey("crttf_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    key_partners = Column(JSON, nullable=False)
    key_activities = Column(JSON, nullable=False)
    key_resources = Column(JSON, nullable=False)
    value_propositions = Column(JSON, nullable=False)
    customer_relationships = Column(JSON, nullable=False)
    channels = Column(JSON, nullable=False)
    customer_segments = Column(JSON, nullable=False)
    cost_structure = Column(JSON, nullable=False)
    revenue_streams = Column(JSON, nullable=False)

    project = relationship("CommercializationRegistry", back_populates="business_models")
