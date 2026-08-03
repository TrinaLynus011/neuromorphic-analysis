from sqlalchemy import Column, String, ForeignKey, DateTime, Integer, JSON, Double, Boolean, Text
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class ResearchProject(Base, UUIDMixin, TimestampMixin):
    """
    Registry for active scientific clinical studies and research projects.
    """
    __tablename__ = "research_projects"
    __table_args__ = {"comment": "Registry for clinical research projects"}

    title = Column(String(255), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(50), default="DRAFT", nullable=False, comment="DRAFT, ACTIVE, COMPLETED, ARCHIVED")
    principal_investigator = Column(String(100), nullable=False)

    hypotheses = relationship("Hypothesis", back_populates="project", cascade="all, delete-orphan")
    protocols = relationship("StudyProtocol", back_populates="project", cascade="all, delete-orphan")
    datasets = relationship("DatasetRegistry", back_populates="project", cascade="all, delete-orphan")
    publication_assets = relationship("PublicationAsset", back_populates="project", cascade="all, delete-orphan")


class Hypothesis(Base, UUIDMixin, TimestampMixin):
    """
    Scientific hypotheses details linked to projects.
    """
    __tablename__ = "research_hypotheses"
    __table_args__ = {"comment": "Registry for research questions and hypotheses"}

    project_id = Column(ForeignKey("research_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    research_question = Column(Text, nullable=False)
    hypothesis_statement = Column(Text, nullable=False)
    objectives = Column(JSON, nullable=False, comment="List of goals")
    expected_outcomes = Column(JSON, nullable=False, comment="Expected results")
    acceptance_criteria = Column(JSON, nullable=False, comment="Statistical evaluation criteria")
    risk_assessment = Column(JSON, nullable=True, comment="Potential study execution risks")
    novelty_mapping = Column(JSON, nullable=True, comment="State-of-the-art gap analysis")

    project = relationship("ResearchProject", back_populates="hypotheses")


class StudyProtocol(Base, UUIDMixin, TimestampMixin):
    """
    Study design and clinical patient inclusion/exclusion criteria.
    """
    __tablename__ = "research_study_protocols"
    __table_args__ = {"comment": "Study protocols, population boundaries, and inclusion rules"}

    project_id = Column(ForeignKey("research_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    protocol_name = Column(String(150), nullable=False)
    study_design = Column(String(100), nullable=False, comment="RCT, OBSERVATIONAL_COHORT, RETROSPECTIVE")
    population_definition = Column(Text, nullable=False)
    inclusion_criteria = Column(JSON, nullable=False)
    exclusion_criteria = Column(JSON, nullable=False)
    evaluation_metrics = Column(JSON, nullable=False)
    outcome_measures = Column(JSON, nullable=False)
    version = Column(String(50), default="1.0.0", nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

    project = relationship("ResearchProject", back_populates="protocols")


class DatasetRegistry(Base, UUIDMixin, TimestampMixin):
    """
    FAIR data registry for clinical datasets (synthetic and real cohorts).
    """
    __tablename__ = "research_dataset_registry"
    __table_args__ = {"comment": "FAIR dataset registry and profiling data"}

    project_id = Column(ForeignKey("research_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    dataset_name = Column(String(150), nullable=False)
    version = Column(String(50), nullable=False)
    lineage_details = Column(JSON, nullable=False, comment="Origin details of dataset features")
    metadata_schema = Column(JSON, nullable=False, comment="JSON schema for validation")
    quality_metrics = Column(JSON, nullable=False, comment="Missing rate, OOD records")
    bias_metrics = Column(JSON, nullable=True, comment="Demographics bias distributions")
    storage_uri = Column(String(255), nullable=False)
    is_synthetic = Column(Boolean, default=False, nullable=False)

    project = relationship("ResearchProject", back_populates="datasets")


class PublicationAsset(Base, UUIDMixin, TimestampMixin):
    """
    Generated artifacts for clinical papers, LaTeX tables, or figures.
    """
    __tablename__ = "research_publication_assets"
    __table_args__ = {"comment": "Generated artifacts for research papers"}

    project_id = Column(ForeignKey("research_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    asset_name = Column(String(150), nullable=False)
    asset_type = Column(String(50), nullable=False, comment="FIGURE, TABLE, METHODOLOGY_REPORT, SUMMARY")
    file_path = Column(String(255), nullable=False)
    citation_metadata = Column(JSON, nullable=False, comment="BibTeX reference format attributes")

    project = relationship("ResearchProject", back_populates="publication_assets")


class ExperimentLog(Base, UUIDMixin, TimestampMixin):
    """
    Reproducibility metadata snapshots bound to experiment runs.
    """
    __tablename__ = "research_experiment_reproducibility_logs"
    __table_args__ = {"comment": "Detailed execution logs capturing reproducible states"}

    experiment_id = Column(ForeignKey("research_experiments.id", ondelete="CASCADE"), nullable=True, index=True)
    run_id = Column(ForeignKey("research_experiment_runs.id", ondelete="CASCADE"), nullable=True, index=True)
    code_version = Column(String(50), nullable=False)
    git_commit = Column(String(40), nullable=False)
    docker_image = Column(String(150), nullable=False)
    random_seed = Column(Integer, nullable=False)
    configuration_snapshot = Column(JSON, nullable=False)
    execution_environment = Column(JSON, nullable=False)
    log_output = Column(Text, nullable=True)
    timestamp = Column(DateTime(timezone=True), nullable=False)

    experiment = relationship("Experiment")
    run = relationship("ExperimentRun")
