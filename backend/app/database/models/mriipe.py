from sqlalchemy import Column, String, ForeignKey, DateTime, Integer, JSON, Double, Boolean, Text
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class MasterRegistry(Base, UUIDMixin, TimestampMixin):
    """
    Top-level project registration mapping all modular portfolios and roadmaps.
    """
    __tablename__ = "mriipe_master_registries"
    __table_args__ = {"comment": "Registry for active program listings"}

    title = Column(String(255), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(50), default="ACTIVE", nullable=False)

    nodes = relationship("MriipeNode", back_populates="registry", cascade="all, delete-orphan")
    edges = relationship("MriipeEdge", back_populates="registry", cascade="all, delete-orphan")
    evidence = relationship("MasterEvidenceRegistry", back_populates="registry", cascade="all, delete-orphan")
    publications = relationship("MasterPublicationPortfolio", back_populates="registry", cascade="all, delete-orphan")
    patents = relationship("MasterPatentPortfolio", back_populates="registry", cascade="all, delete-orphan")
    commercializations = relationship("MasterCommercializationPortfolio", back_populates="registry", cascade="all, delete-orphan")
    roadmaps = relationship("MasterInnovationRoadmap", back_populates="registry", cascade="all, delete-orphan")


class MriipeNode(Base, UUIDMixin, TimestampMixin):
    """
    Semantic knowledge graph nodes tracking program dependencies.
    """
    __tablename__ = "mriipe_nodes"
    __table_args__ = {"comment": "Knowledge graph nodes"}

    registry_id = Column(ForeignKey("mriipe_master_registries.id", ondelete="CASCADE"), nullable=False, index=True)
    label = Column(String(150), nullable=False)
    node_type = Column(String(100), nullable=False, comment="PEOPLE, PROJECT, DATASET, MODEL, PUBLICATION, PATENT, ASSET")
    properties = Column(JSON, nullable=True)

    registry = relationship("MasterRegistry", back_populates="nodes")


class MriipeEdge(Base, UUIDMixin, TimestampMixin):
    """
    Semantic knowledge graph edges linking nodes together.
    """
    __tablename__ = "mriipe_edges"
    __table_args__ = {"comment": "Knowledge graph edges"}

    registry_id = Column(ForeignKey("mriipe_master_registries.id", ondelete="CASCADE"), nullable=False, index=True)
    source_id = Column(ForeignKey("mriipe_nodes.id", ondelete="CASCADE"), nullable=False, index=True)
    target_id = Column(ForeignKey("mriipe_nodes.id", ondelete="CASCADE"), nullable=False, index=True)
    relationship_type = Column(String(100), nullable=False, comment="DEVELOPED_BY, USED_FOR, PROVED_BY, CITES, IMPLEMENTS")

    registry = relationship("MasterRegistry", back_populates="edges")


class MasterEvidenceRegistry(Base, UUIDMixin, TimestampMixin):
    """
    Traces requirements to design decisions, benchmarks, validation outcomes, publications, and patent claims.
    """
    __tablename__ = "mriipe_evidence_registry"
    __table_args__ = {"comment": "Full traceability mapping requirements to validation evidence"}

    registry_id = Column(ForeignKey("mriipe_master_registries.id", ondelete="CASCADE"), nullable=False, index=True)
    requirement_code = Column(String(100), nullable=False)
    design_decision = Column(Text, nullable=False)
    experiment_id = Column(String(255), nullable=False)
    benchmark_outcome = Column(JSON, nullable=False)
    validation_status = Column(String(50), nullable=False)
    patent_claim_reference = Column(String(100), nullable=True)

    registry = relationship("MasterRegistry", back_populates="evidence")


class MasterPublicationPortfolio(Base, UUIDMixin, TimestampMixin):
    """
    Archives of all conference/journal manuscripts, reviews, and supplementary files.
    """
    __tablename__ = "mriipe_publications"
    __table_args__ = {"comment": "Archives of published papers"}

    registry_id = Column(ForeignKey("mriipe_master_registries.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), unique=True, nullable=False)
    venue = Column(String(255), nullable=False)
    status = Column(String(50), default="ARCHIVED", nullable=False)
    reviewer_responses = Column(JSON, nullable=True)
    supplementary_material = Column(JSON, nullable=True)

    registry = relationship("MasterRegistry", back_populates="publications")


class MasterPatentPortfolio(Base, UUIDMixin, TimestampMixin):
    """
    Organizes all patent families, claims trees, and licensing opportunities.
    """
    __tablename__ = "mriipe_patents"
    __table_args__ = {"comment": "Archives of patent packages"}

    registry_id = Column(ForeignKey("mriipe_master_registries.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), unique=True, nullable=False)
    status = Column(String(50), default="ARCHIVED", nullable=False)
    claims_tree = Column(JSON, nullable=False)
    evidence_package = Column(JSON, nullable=False)
    licensing_assets = Column(JSON, nullable=False)

    registry = relationship("MasterRegistry", back_populates="patents")


class MasterCommercializationPortfolio(Base, UUIDMixin, TimestampMixin):
    """
    Tracks pricing, tech readiness, deployment plans, and investment assets.
    """
    __tablename__ = "mriipe_commercialization"
    __table_args__ = {"comment": "Commercialization strategic parameters"}

    registry_id = Column(ForeignKey("mriipe_master_registries.id", ondelete="CASCADE"), nullable=False, index=True)
    technology_readiness_level = Column(Integer, nullable=False)
    deployment_plans = Column(JSON, nullable=False)
    business_models = Column(JSON, nullable=False)
    partner_ecosystem = Column(JSON, nullable=False)

    registry = relationship("MasterRegistry", back_populates="commercializations")


class MasterInnovationRoadmap(Base, UUIDMixin, TimestampMixin):
    """
    Registers 1-year, 3-year, and 5-year academic and industrial timelines.
    """
    __tablename__ = "mriipe_roadmaps"
    __table_args__ = {"comment": "Innovation roadmaps timelines"}

    registry_id = Column(ForeignKey("mriipe_master_registries.id", ondelete="CASCADE"), nullable=False, index=True)
    horizon_1_year = Column(JSON, nullable=False)
    horizon_3_year = Column(JSON, nullable=False)
    horizon_5_year = Column(JSON, nullable=False)
    academic_roadmap = Column(JSON, nullable=False)
    industrial_roadmap = Column(JSON, nullable=False)

    registry = relationship("MasterRegistry", back_populates="roadmaps")
