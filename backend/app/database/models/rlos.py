from sqlalchemy import Column, String, ForeignKey, DateTime, Integer, JSON, Double, Boolean, Text
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class KnowledgeEntry(Base, UUIDMixin, TimestampMixin):
    """
    Stores scientific hypotheses, research questions, lessons learned, and future ideas.
    """
    __tablename__ = "rlos_knowledge_entries"
    __table_args__ = {"comment": "Registry for research lab knowledge items"}

    category = Column(String(100), nullable=False, comment="RESEARCH_QUESTION, HYPOTHESIS, LESSONS_LEARNED, FUTURE_IDEA")
    title = Column(String(255), unique=True, nullable=False)
    content = Column(Text, nullable=False)
    metadata_json = Column(JSON, nullable=True, comment="Metadata properties (authors, tags, keywords)")


class ResearchArchive(Base, UUIDMixin, TimestampMixin):
    """
    Holds general research project scopes, roadmaps, milestones, and contributors.
    """
    __tablename__ = "rlos_archives"
    __table_args__ = {"comment": "Registry for lab archives"}

    project_name = Column(String(255), unique=True, nullable=False)
    roadmap = Column(JSON, nullable=False, comment="Roadmap milestones list")
    contributors = Column(JSON, nullable=False, comment="List of contributors and roles")
    timeline = Column(JSON, nullable=False, comment="Research history milestones")


class NotebookEntry(Base, UUIDMixin, TimestampMixin):
    """
    Daily lab notebook logs tracking experiment notes, bug histories, and validations.
    """
    __tablename__ = "rlos_notebook_entries"
    __table_args__ = {"comment": "Daily lab notebook logs"}

    entry_date = Column(DateTime, nullable=False)
    title = Column(String(255), nullable=False)
    notes = Column(Text, nullable=False)
    code_evolution = Column(Text, nullable=True)
    performance_improvements = Column(JSON, nullable=True, comment="Captured vital latency changes")


class DatasetRecord(Base, UUIDMixin, TimestampMixin):
    """
    Dataset catalog tracking dataset metadata, versions, and quality profiles.
    """
    __tablename__ = "rlos_datasets"
    __table_args__ = {"comment": "Registry of research datasets"}

    name = Column(String(255), unique=True, nullable=False)
    version = Column(String(50), nullable=False)
    dataset_type = Column(String(100), nullable=False, comment="SYNTHETIC, REAL")
    metadata_json = Column(JSON, nullable=False, comment="Dimensions, column schema description")
    quality_reports = Column(JSON, nullable=True, comment="Statistical quality scores")
    licensing = Column(String(150), default="MIT", nullable=False)


class ModelRecord(Base, UUIDMixin, TimestampMixin):
    """
    Model catalog tracking training runs, binaries, evaluation reports, and deployment status.
    """
    __tablename__ = "rlos_models"
    __table_args__ = {"comment": "Registry of SNN and ML models"}

    name = Column(String(255), unique=True, nullable=False)
    version = Column(String(50), nullable=False)
    framework = Column(String(100), nullable=False, comment="Norse SNN, PyTorch, XGBoost")
    evaluation_reports = Column(JSON, nullable=False, comment="Evaluation metrics (AUROC, F1, latency)")
    deployment_status = Column(String(50), default="OFFLINE", nullable=False, comment="OFFLINE, STAGING, PRODUCTION")
    performance_history = Column(JSON, nullable=True, comment="Hardware-level profiling logs")


class PublicationRecord(Base, UUIDMixin, TimestampMixin):
    """
    Archives of conference/journal manuscripts, reviews, and supplementary files.
    """
    __tablename__ = "rlos_publications"
    __table_args__ = {"comment": "Archives of published papers"}

    title = Column(String(255), unique=True, nullable=False)
    venue = Column(String(255), nullable=False, comment="Conference/Journal venue name")
    status = Column(String(50), default="ARCHIVED", nullable=False)
    manuscript_url = Column(String(255), nullable=True)
    reviewer_responses = Column(JSON, nullable=True, comment="Peer-review rebuttals")
    supplementary_material = Column(JSON, nullable=True, comment="Glossary and Docker specs link")


class PatentRecord(Base, UUIDMixin, TimestampMixin):
    """
    Archives of patent applications, claims, drawing specs, and evidence links.
    """
    __tablename__ = "rlos_patents"
    __table_args__ = {"comment": "Archives of patent portfolio packages"}

    title = Column(String(255), unique=True, nullable=False)
    status = Column(String(50), default="ARCHIVED", nullable=False)
    claims_tree = Column(JSON, nullable=False)
    evidence_package = Column(JSON, nullable=False)
    commercialization_assets = Column(JSON, nullable=False)


class DecisionRecord(Base, UUIDMixin, TimestampMixin):
    """
    Architecture Decision Records (ADRs) tracking trade-offs and technology choices.
    """
    __tablename__ = "rlos_decisions"
    __table_args__ = {"comment": "Architecture Decision Records"}

    title = Column(String(255), unique=True, nullable=False)
    context = Column(Text, nullable=False)
    decision = Column(Text, nullable=False)
    consequences = Column(Text, nullable=False)
    rejected_alternatives = Column(JSON, nullable=True, comment="List of alternative architectures rejected")
