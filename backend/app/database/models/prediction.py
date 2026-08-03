from sqlalchemy import Column, String, ForeignKey, DateTime, Double, JSON, Boolean
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class PredictionModel(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "prediction_models"
    __table_args__ = {"comment": "Registry of registered ML/SNN prediction models"}

    name = Column(String(100), nullable=False, comment="Name of the model")
    version = Column(String(50), nullable=False, comment="Semantic version code (e.g. 1.2.0)")
    architecture_type = Column(String(50), nullable=False, comment="E.g. classical, deep_learning, spiking_neural_network")
    parameters = Column(JSON, default=dict, nullable=True, comment="Model configurations")
    is_active = Column(Boolean, default=False, nullable=False, comment="Flag identifying active deployment status")

    predictions = relationship("RiskPrediction", back_populates="model", cascade="all, delete-orphan")
    governance_history = relationship("GovernanceHistory", back_populates="model", cascade="all, delete-orphan")

class RiskPrediction(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "prediction_risk_predictions"
    __table_args__ = {"comment": "Continuous hospital readmission risk prediction results"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    model_id = Column(ForeignKey("prediction_models.id", ondelete="RESTRICT"), nullable=False, index=True, comment="Model reference")
    risk_score = Column(Double, nullable=False, comment="Readmission probability value (0.0 - 1.0)")
    classification = Column(String(50), nullable=False, index=True, comment="LOW, MEDIUM, HIGH, CRITICAL classification")
    generated_at = Column(DateTime(timezone=True), index=True, nullable=False, comment="Timestamp prediction was calculated")

    patient = relationship("Patient", back_populates="predictions")
    model = relationship("PredictionModel", back_populates="predictions")
    
    # Explainability mapping
    shap_explanation = relationship("ShapExplanation", uselist=False, back_populates="prediction", cascade="all, delete-orphan")
    feature_importances = relationship("FeatureImportance", back_populates="prediction", cascade="all, delete-orphan")
    recommendations = relationship("Recommendation", back_populates="prediction")
    history = relationship("PredictionHistory", back_populates="prediction", cascade="all, delete-orphan")
    snapshots = relationship("PredictionSnapshot", back_populates="prediction", cascade="all, delete-orphan")

class PredictionHistory(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "prediction_history"
    __table_args__ = {"comment": "Audit history of prediction tracking logs"}

    prediction_id = Column(ForeignKey("prediction_risk_predictions.id", ondelete="CASCADE"), nullable=False, index=True, comment="Risk prediction reference")
    risk_score = Column(Double, nullable=False, comment="Logged historical score")
    generated_at = Column(DateTime(timezone=True), nullable=False, comment="Timestamp")

    prediction = relationship("RiskPrediction", back_populates="history")

class PredictionSnapshot(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "prediction_snapshots"
    __table_args__ = {"comment": "Immutable patient vital snapshot at the moment of prediction"}

    prediction_id = Column(ForeignKey("prediction_risk_predictions.id", ondelete="CASCADE"), nullable=False, index=True, comment="Risk prediction reference")
    feature_state = Column(JSON, nullable=False, comment="JSON snapshot of vital signs used as model features")

    prediction = relationship("RiskPrediction", back_populates="snapshots")
