from sqlalchemy import Column, String, ForeignKey, DateTime, Integer, JSON, Double, Boolean, Text
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class PatentPortfolio(Base, UUIDMixin, TimestampMixin):
    """
    Top-level patent portfolio project registry.
    """
    __tablename__ = "patent_portfolios"
    __table_args__ = {"comment": "Registry for active patent portfolios"}

    title = Column(String(255), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(50), default="IDENTIFIED", nullable=False, comment="IDENTIFIED, DRAFTED, FILED, GRANTED")
    inventors = Column(JSON, nullable=False, comment="List of inventor names")
    filing_strategy = Column(String(255), nullable=True, comment="E.g. PCT, USPTO, EPO")

    innovations = relationship("InnovationRegistry", back_populates="portfolio", cascade="all, delete-orphan")
    claims = relationship("ClaimRepository", back_populates="portfolio", cascade="all, delete-orphan")
    prior_art = relationship("PriorArtRepository", back_populates="portfolio", cascade="all, delete-orphan")
    evidence = relationship("PatentEvidenceRegistry", back_populates="portfolio", cascade="all, delete-orphan")
    commercialization_assets = relationship("CommercializationAsset", back_populates="portfolio", cascade="all, delete-orphan")


class InnovationRegistry(Base, UUIDMixin, TimestampMixin):
    """
    Registry for discovered novel elements: algorithms, architectures, workflows, metrics, etc.
    """
    __tablename__ = "patent_innovation_registry"
    __table_args__ = {"comment": "Registry of identified novel patentable features"}

    portfolio_id = Column(ForeignKey("patent_portfolios.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(150), nullable=False)
    innovation_type = Column(String(100), nullable=False, comment="ALGORITHM, ARCHITECTURE, WORKFLOW, DATA_STRUCTURE, EXPLAINABILITY, GOVERNANCE, SIMULATION")
    technical_description = Column(Text, nullable=False)
    novelty_justification = Column(Text, nullable=False)
    performance_gain = Column(String(255), nullable=True)

    portfolio = relationship("PatentPortfolio", back_populates="innovations")


class ClaimRepository(Base, UUIDMixin, TimestampMixin):
    """
    Persisted structures for patent claims technical drafting.
    """
    __tablename__ = "patent_claims"
    __table_args__ = {"comment": "Draft claims for patent portfolio"}

    portfolio_id = Column(ForeignKey("patent_portfolios.id", ondelete="CASCADE"), nullable=False, index=True)
    claim_number = Column(Integer, nullable=False)
    claim_type = Column(String(50), nullable=False, comment="INDEPENDENT, DEPENDENT")
    claim_text = Column(Text, nullable=False)
    parent_claim_number = Column(Integer, nullable=True, comment="Reference to parent claim if dependent")
    feature_mapping = Column(JSON, nullable=False, comment="List of system feature requirements satisfied")

    portfolio = relationship("PatentPortfolio", back_populates="claims")


class PriorArtRepository(Base, UUIDMixin, TimestampMixin):
    """
    Persisted references and novelty comparisons with prior art.
    """
    __tablename__ = "patent_prior_art"
    __table_args__ = {"comment": "Prior art databases and differentiation"}

    portfolio_id = Column(ForeignKey("patent_portfolios.id", ondelete="CASCADE"), nullable=False, index=True)
    citation_reference = Column(String(255), nullable=False)
    title = Column(String(255), nullable=False)
    similarity_level = Column(String(50), nullable=False, comment="HIGH, MEDIUM, LOW")
    differentiation = Column(Text, nullable=False)
    inventive_step_notes = Column(Text, nullable=False)

    portfolio = relationship("PatentPortfolio", back_populates="prior_art")


class PatentEvidenceRegistry(Base, UUIDMixin, TimestampMixin):
    """
    Links scientific experiments, benchmarks, and validation results as evidentiary proof.
    """
    __tablename__ = "patent_evidence"
    __table_args__ = {"comment": "Links database experiments to patent claims"}

    portfolio_id = Column(ForeignKey("patent_portfolios.id", ondelete="CASCADE"), nullable=False, index=True)
    claim_reference = Column(String(50), nullable=False, comment="E.g. Claim 1, Claim 5")
    evidence_type = Column(String(100), nullable=False, comment="BENCHMARK, VIRTUAL_TRIAL, STATISTICAL, SCIENTIFIC")
    reference_id = Column(String(255), nullable=False, comment="UUID reference to experiment or validation log")
    summary_data = Column(JSON, nullable=False, comment="Metrics proving performance or compliance")

    portfolio = relationship("PatentPortfolio", back_populates="evidence")


class CommercializationAsset(Base, UUIDMixin, TimestampMixin):
    """
    Tracks licensing targets, technology readiness, and positioning matrices.
    """
    __tablename__ = "patent_commercialization_assets"
    __table_args__ = {"comment": "Commercialization details for patent portfolio"}

    portfolio_id = Column(ForeignKey("patent_portfolios.id", ondelete="CASCADE"), nullable=False, index=True)
    technology_readiness_level = Column(Integer, nullable=False, comment="TRL scale 1 to 9")
    licensing_opportunities = Column(JSON, nullable=False, comment="List of target licensing sectors")
    value_proposition = Column(Text, nullable=False)
    competitive_positioning = Column(Text, nullable=False)
    commercial_advantages = Column(JSON, nullable=False, comment="List of commercial advantages")

    portfolio = relationship("PatentPortfolio", back_populates="commercialization_assets")
