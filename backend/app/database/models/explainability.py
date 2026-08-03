from sqlalchemy import Column, String, ForeignKey, DateTime, Double, JSON
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class ShapExplanation(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "explainability_shap"
    __table_args__ = {"comment": "Post-hoc SHAP explainability attributions"}

    prediction_id = Column(ForeignKey("prediction_risk_predictions.id", ondelete="CASCADE"), unique=True, nullable=False, index=True, comment="Prediction reference")
    shapley_values = Column(JSON, nullable=False, comment="JSON mapping features to their Shapley attributions")
    base_value = Column(Double, nullable=False, comment="Expected base prediction rate output")

    prediction = relationship("RiskPrediction", back_populates="shap_explanation")

class FeatureImportance(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "explainability_feature_importance"
    __table_args__ = {"comment": "Normalized feature importance scores for predictions"}

    prediction_id = Column(ForeignKey("prediction_risk_predictions.id", ondelete="CASCADE"), nullable=False, index=True, comment="Prediction reference")
    feature_name = Column(String(100), nullable=False, comment="Name of the physiological or EHR feature")
    importance_value = Column(Double, nullable=False, comment="Normalized importance weight")

    prediction = relationship("RiskPrediction", back_populates="feature_importances")

class ExplanationHistory(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "explainability_history"
    __table_args__ = {"comment": "Archived local explanation histories"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    explanation_details = Column(JSON, nullable=False, comment="Explainability archive snapshot data")
    generated_at = Column(DateTime(timezone=True), index=True, nullable=False, comment="Generation time")
