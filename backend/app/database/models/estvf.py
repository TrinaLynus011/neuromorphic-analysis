from sqlalchemy import Column, String, ForeignKey, DateTime, Integer, JSON, Double, Boolean, Text
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class ExplanationRegistry(Base, UUIDMixin, TimestampMixin):
    """
    Registry for version-controlled, reproducible model explanations (SHAP/LIME).
    """
    __tablename__ = "explainability_registry"
    __table_args__ = {"comment": "Registry for AI model explanation artifacts"}

    prediction_id = Column(String(100), index=True, nullable=True, comment="Reference to the risk prediction log")
    explanation_method = Column(String(50), nullable=False, comment="E.g., SHAP, LIME, Integrated Gradients")
    explanation_data = Column(JSON, nullable=False, comment="Feature attributions and weights dictionary")
    version = Column(String(50), default="1.0.0", nullable=False)

    feedbacks = relationship("ClinicianFeedback", back_populates="explanation", cascade="all, delete-orphan")
    metrics = relationship("ValidationMetric", back_populates="explanation", cascade="all, delete-orphan")


class TrustScore(Base, UUIDMixin, TimestampMixin):
    """
    Multidimensional trust analytics generated for clinical predictions and recommendations.
    """
    __tablename__ = "explainability_trust_scores"
    __table_args__ = {"comment": "Multidimensional trust index scores"}

    prediction_id = Column(String(100), index=True, nullable=True)
    clinician_trust_score = Column(Double, nullable=False)
    patient_trust_score = Column(Double, nullable=False)
    model_trust_score = Column(Double, nullable=False)
    explanation_trust_score = Column(Double, nullable=False)
    recommendation_trust_score = Column(Double, nullable=False)
    overall_ai_trust_score = Column(Double, nullable=False)


class ClinicianFeedback(Base, UUIDMixin, TimestampMixin):
    """
    Clinician-entered ratings regarding explanation usefulness, interpretability, and decision confidence.
    """
    __tablename__ = "explainability_clinician_feedback"
    __table_args__ = {"comment": "Clinician trust questionnaires and feedback logs"}

    explanation_id = Column(ForeignKey("explainability_registry.id", ondelete="CASCADE"), nullable=False, index=True)
    clinician_id = Column(String(100), nullable=False)
    rating = Column(Double, nullable=False, comment="1.0 to 5.0 rating scale")
    decision_confidence = Column(Double, nullable=False, comment="Clinician self-reported confidence index")
    cognitive_load_score = Column(Double, nullable=False, comment="Estimated mental effort rating")
    reading_time_seconds = Column(Double, nullable=False, comment="Time spent reading explanation")
    feedback_text = Column(Text, nullable=True)

    explanation = relationship("ExplanationRegistry", back_populates="feedbacks")


class ValidationMetric(Base, UUIDMixin, TimestampMixin):
    """
    Explanation science metrics evaluating mathematical consistency, completeness, and fidelity.
    """
    __tablename__ = "explainability_validation_metrics"
    __table_args__ = {"comment": "Mathematical validation metrics of explanations"}

    explanation_id = Column(ForeignKey("explainability_registry.id", ondelete="CASCADE"), nullable=False, index=True)
    completeness = Column(Double, nullable=False, comment="Completeness rating")
    consistency = Column(Double, nullable=False, comment="Consistency across iterations")
    fidelity = Column(Double, nullable=False, comment="Model prediction fidelity")
    simplicity = Column(Double, nullable=False, comment="Explanation entropy or simplicity index")
    temporal_stability = Column(Double, nullable=False, comment="Stability over time window")

    explanation = relationship("ExplanationRegistry", back_populates="metrics")
