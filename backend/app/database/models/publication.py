from sqlalchemy import Column, String, ForeignKey, DateTime, Integer, JSON, Double, Boolean, Text
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class PublicationProject(Base, UUIDMixin, TimestampMixin):
    """
    Top-level publication project registry container.
    """
    __tablename__ = "publication_projects"
    __table_args__ = {"comment": "Registry for active scientific publications projects"}

    title = Column(String(255), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(50), default="DRAFT", nullable=False, comment="DRAFT, COMPLETED, SUBMITTED")
    principal_investigator = Column(String(100), nullable=False)

    manuscripts = relationship("Manuscript", back_populates="project", cascade="all, delete-orphan")
    figures = relationship("PublicationFigure", back_populates="project", cascade="all, delete-orphan")
    tables = relationship("PublicationTable", back_populates="project", cascade="all, delete-orphan")
    references = relationship("PublicationReference", back_populates="project", cascade="all, delete-orphan")
    submissions = relationship("SubmissionHistory", back_populates="project", cascade="all, delete-orphan")
    artifacts = relationship("ArtifactRegistry", back_populates="project", cascade="all, delete-orphan")


class Manuscript(Base, UUIDMixin, TimestampMixin):
    """
    Holds generated manuscript sections and final compiled LaTeX document contents.
    """
    __tablename__ = "publication_manuscripts"
    __table_args__ = {"comment": "Generated manuscripts for research papers"}

    project_id = Column(ForeignKey("publication_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    abstract = Column(Text, nullable=False)
    keywords = Column(JSON, nullable=False, comment="List of scientific keywords")
    introduction = Column(Text, nullable=False)
    related_work = Column(Text, nullable=False)
    methodology = Column(Text, nullable=False)
    system_architecture = Column(Text, nullable=False)
    implementation = Column(Text, nullable=False)
    experimental_setup = Column(Text, nullable=False)
    results = Column(Text, nullable=False)
    discussion = Column(Text, nullable=False)
    limitations = Column(Text, nullable=False)
    future_work = Column(Text, nullable=False)
    conclusion = Column(Text, nullable=False)
    acknowledgements = Column(Text, nullable=False)
    latex_content = Column(Text, nullable=True, comment="Fully compiled LaTeX document code")
    pdf_path = Column(String(255), nullable=True, comment="Path to compiled manuscript PDF if generated")

    project = relationship("PublicationProject", back_populates="manuscripts")


class PublicationFigure(Base, UUIDMixin, TimestampMixin):
    """
    Persists publication-ready SVGs/vector metrics representing various system aspects.
    """
    __tablename__ = "publication_figures"
    __table_args__ = {"comment": "Generated figures and SVG paths for manuscript"}

    project_id = Column(ForeignKey("publication_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(150), nullable=False)
    caption = Column(Text, nullable=False)
    figure_type = Column(String(50), nullable=False, comment="ARCHITECTURE, KNOWLEDGE_GRAPH, DIGITAL_TWIN, etc.")
    file_path = Column(String(255), nullable=False)
    svg_data = Column(Text, nullable=False, comment="XML SVG structure of generated figure")

    project = relationship("PublicationProject", back_populates="figures")


class PublicationTable(Base, UUIDMixin, TimestampMixin):
    """
    Persists clinical tables, ablation studies, and complexity summaries in LaTeX & Markdown formats.
    """
    __tablename__ = "publication_tables"
    __table_args__ = {"comment": "LaTeX and Markdown formatted tables for publication"}

    project_id = Column(ForeignKey("publication_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(150), nullable=False)
    caption = Column(Text, nullable=False)
    table_type = Column(String(50), nullable=False, comment="DATASET_SUMMARY, MODEL_COMPARISON, etc.")
    latex_code = Column(Text, nullable=False, comment="Ready-to-use LaTeX tabular block")
    markdown_code = Column(Text, nullable=False, comment="Markdown table presentation")
    data_json = Column(JSON, nullable=False, comment="Structured JSON data for table cell elements")

    project = relationship("PublicationProject", back_populates="tables")


class PublicationReference(Base, UUIDMixin, TimestampMixin):
    """
    Bibliography and BibTeX citations mapped to the publication.
    """
    __tablename__ = "publication_references"
    __table_args__ = {"comment": "Citations and bibliography registry"}

    project_id = Column(ForeignKey("publication_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    citation_key = Column(String(100), nullable=False, comment="BibTeX identifier key")
    title = Column(String(255), nullable=False)
    authors = Column(String(255), nullable=False)
    venue = Column(String(255), nullable=False)
    year = Column(Integer, nullable=False)
    bibtex = Column(Text, nullable=False, comment="Raw BibTeX reference format")

    project = relationship("PublicationProject", back_populates="references")


class SubmissionHistory(Base, UUIDMixin, TimestampMixin):
    """
    Submission records, peer-review comments, and rebuttal template logs.
    """
    __tablename__ = "publication_submission_history"
    __table_args__ = {"comment": "Tracked academic submission attempts"}

    project_id = Column(ForeignKey("publication_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    venue = Column(String(100), nullable=False)
    submission_date = Column(DateTime(timezone=True), nullable=False)
    status = Column(String(50), default="PENDING", nullable=False, comment="PENDING, REJECTED, REVISION, ACCEPTED")
    review_comments = Column(Text, nullable=True)
    rebuttal_text = Column(Text, nullable=True)

    project = relationship("PublicationProject", back_populates="submissions")


class ArtifactRegistry(Base, UUIDMixin, TimestampMixin):
    """
    Reproducibility packages, snapping code snapshots and config.
    """
    __tablename__ = "publication_artifact_registry"
    __table_args__ = {"comment": "FAIR reproducibility packages registry"}

    project_id = Column(ForeignKey("publication_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(150), nullable=False)
    artifact_type = Column(String(50), nullable=False, comment="README, INSTALLATION_GUIDE, DOCKER_INSTRUCTIONS, etc.")
    file_path = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)

    project = relationship("PublicationProject", back_populates="artifacts")
