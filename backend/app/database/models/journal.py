from sqlalchemy import Column, String, ForeignKey, DateTime, Integer, JSON, Double, Boolean, Text
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class JournalProject(Base, UUIDMixin, TimestampMixin):
    """
    Top-level scientific clinical journal project registry.
    """
    __tablename__ = "journal_projects"
    __table_args__ = {"comment": "Registry for active journal research projects"}

    title = Column(String(255), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(50), default="DRAFT", nullable=False, comment="DRAFT, SUBMITTED, REVISION, ACCEPTED, REJECTED")
    principal_investigator = Column(String(100), nullable=False)

    manuscripts = relationship("JournalManuscript", back_populates="project", cascade="all, delete-orphan")
    experiments = relationship("ExtendedExperiment", back_populates="project", cascade="all, delete-orphan")
    literature = relationship("LiteraturePaper", back_populates="project", cascade="all, delete-orphan")
    supplementary_assets = relationship("SupplementaryAsset", back_populates="project", cascade="all, delete-orphan")
    revisions = relationship("JournalRevisionHistory", back_populates="project", cascade="all, delete-orphan")
    reviewer_responses = relationship("ReviewerResponse", back_populates="project", cascade="all, delete-orphan")


class JournalManuscript(Base, UUIDMixin, TimestampMixin):
    """
    Journal manuscript sections and full compiled LaTeX document contents.
    """
    __tablename__ = "journal_manuscripts"
    __table_args__ = {"comment": "Generated manuscripts for research journals"}

    project_id = Column(ForeignKey("journal_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    abstract = Column(Text, nullable=False)
    keywords = Column(JSON, nullable=False, comment="List of scientific keywords")
    
    # Extended Journal Sections
    extended_introduction = Column(Text, nullable=False)
    comprehensive_related_work = Column(Text, nullable=False)
    research_gap_analysis = Column(Text, nullable=False)
    clinical_background = Column(Text, nullable=False)
    mathematical_formulation = Column(Text, nullable=False)
    system_architecture = Column(Text, nullable=False)
    algorithmic_details = Column(Text, nullable=False)
    experimental_design = Column(Text, nullable=False)
    statistical_validation = Column(Text, nullable=False)
    threats_to_validity = Column(Text, nullable=False)
    ethical_considerations = Column(Text, nullable=False)
    clinical_implications = Column(Text, nullable=False)
    limitations = Column(Text, nullable=False)
    future_research_directions = Column(Text, nullable=False)
    conclusion = Column(Text, nullable=False)
    
    latex_content = Column(Text, nullable=True, comment="Fully compiled LaTeX document code")
    pdf_path = Column(String(255), nullable=True, comment="Path to compiled manuscript PDF if generated")

    project = relationship("JournalProject", back_populates="manuscripts")


class ExtendedExperiment(Base, UUIDMixin, TimestampMixin):
    """
    Details of extended experiments: ablation, sensitivity, scalability, longitudinal, cross-dataset, error analysis.
    """
    __tablename__ = "journal_extended_experiments"
    __table_args__ = {"comment": "Extended journal validation experiments"}

    project_id = Column(ForeignKey("journal_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(150), nullable=False)
    experiment_type = Column(String(50), nullable=False, comment="ABLATION_STUDY, SENSITIVITY_ANALYSIS, SCALABILITY, etc.")
    parameters = Column(JSON, nullable=False, comment="JSON parameters for the run")
    metrics = Column(JSON, nullable=False, comment="JSON evaluation metrics (e.g. accuracy, AUROC, power)")
    results_summary = Column(Text, nullable=False)

    project = relationship("JournalProject", back_populates="experiments")


class LiteraturePaper(Base, UUIDMixin, TimestampMixin):
    """
    Systematic literature review registry of clinical AI papers.
    """
    __tablename__ = "journal_literature_database"
    __table_args__ = {"comment": "Systematic literature review registry"}

    project_id = Column(ForeignKey("journal_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    citation_key = Column(String(100), nullable=False)
    title = Column(String(255), nullable=False)
    authors = Column(String(255), nullable=False)
    journal = Column(String(255), nullable=False)
    year = Column(Integer, nullable=False)
    search_query = Column(String(255), nullable=True)
    inclusion_status = Column(String(50), default="INCLUDED", nullable=False, comment="INCLUDED, EXCLUDED")
    relevance_score = Column(Double, default=1.0, nullable=False)
    quality_assessment = Column(JSON, nullable=False, comment="Structural quality rating parameters")
    extraction_data = Column(JSON, nullable=False, comment="Data points extracted from paper")

    project = relationship("JournalProject", back_populates="literature")


class SupplementaryAsset(Base, UUIDMixin, TimestampMixin):
    """
    Reviewer-ready supplementary assets (figures, tables, appendices, glossaries).
    """
    __tablename__ = "journal_supplementary_assets"
    __table_args__ = {"comment": "Generated supplementary files for reviewers"}

    project_id = Column(ForeignKey("journal_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(150), nullable=False)
    asset_type = Column(String(50), nullable=False, comment="FIGURE, TABLE, APPENDIX, GLOSSARY, ALGORITHM, DIAGRAM")
    file_path = Column(String(255), nullable=False)
    content_data = Column(Text, nullable=False, comment="Markdown or LaTeX representation of asset content")

    project = relationship("JournalProject", back_populates="supplementary_assets")


class JournalRevisionHistory(Base, UUIDMixin, TimestampMixin):
    """
    Tracked revision versions and summary of modifications for editor/reviewer rounds.
    """
    __tablename__ = "journal_revision_history"
    __table_args__ = {"comment": "Tracks revision iterations and change logs"}

    project_id = Column(ForeignKey("journal_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    version = Column(String(50), nullable=False, comment="E.g. R1, R2, Final")
    revision_date = Column(DateTime(timezone=True), nullable=False)
    summary_of_changes = Column(Text, nullable=False)
    manuscript_snapshot = Column(Text, nullable=True, comment="LaTeX manuscript snapshot code")

    project = relationship("JournalProject", back_populates="revisions")


class ReviewerResponse(Base, UUIDMixin, TimestampMixin):
    """
    Map of peer-reviewer comments, clinical responses, actions taken, and manuscript diff locations.
    """
    __tablename__ = "journal_reviewer_responses"
    __table_args__ = {"comment": "Systematic rebuttal mappings for reviewer questions"}

    project_id = Column(ForeignKey("journal_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    reviewer_id = Column(String(50), nullable=False, comment="E.g. Reviewer 1, Clinician Editor")
    comment_id = Column(String(50), nullable=False, comment="E.g. C1.1, C2.3")
    reviewer_comment = Column(Text, nullable=False)
    rebuttal_response = Column(Text, nullable=False)
    action_taken = Column(Text, nullable=False)
    manuscript_diff = Column(Text, nullable=True, comment="LaTeX diff or section modification details")

    project = relationship("JournalProject", back_populates="reviewer_responses")
