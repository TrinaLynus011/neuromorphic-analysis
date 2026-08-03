from datetime import datetime, timezone
from sqlalchemy import Column, String, ForeignKey, DateTime, Double, Integer, Text, Boolean, JSON
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class Recommendation(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "recommendations"
    __table_args__ = {"comment": "Clinical recommendation events triggered by high risk prediction metrics"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    prediction_id = Column(ForeignKey("prediction_risk_predictions.id", ondelete="SET NULL"), nullable=True, index=True, comment="Prediction source context")
    rule_source = Column(String(100), nullable=True, comment="E.g. ACC/AHA guideline section or RL policy code")
    risk_level_trigger = Column(String(50), nullable=False, comment="E.g. HIGH, CRITICAL")
    created_at = Column(DateTime(timezone=True), index=True, nullable=False, default=lambda: datetime.now(timezone.utc), comment="Time recommendations were generated")
    
    # Review workflow fields
    status = Column(String(50), default="pending", nullable=False, comment="pending, approved, rejected, completed")
    clinical_notes = Column(Text, nullable=True, comment="Clinician notes/reasons")
    priority_score = Column(Double, nullable=True, comment="Aggregated priority score (0.0 - 100.0)")
    urgency = Column(String(50), nullable=True, comment="E.g. LOW, MEDIUM, HIGH, CRITICAL")
    severity = Column(String(50), nullable=True, comment="E.g. LOW, MEDIUM, HIGH, CRITICAL")
    clinical_impact = Column(String(100), nullable=True, comment="E.g. High risk reduction, symptom relief")
    confidence = Column(Double, nullable=True, comment="Recommender model confidence (0.0 - 1.0)")
    expected_benefit = Column(Text, nullable=True, comment="Expected risk reduction description")
    intervention_window_hours = Column(Integer, nullable=True, comment="Deadline timeframe for intervention")
    version = Column(String(50), default="1.0.0", nullable=False, comment="Recommendation logic version")

    prediction = relationship("RiskPrediction", back_populates="recommendations")
    patient = relationship("Patient")
    actions = relationship("RecommendationAction", back_populates="recommendation", cascade="all, delete-orphan")
    history = relationship("RecommendationHistory", back_populates="recommendation", cascade="all, delete-orphan")

class RecommendationAction(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "recommendation_actions"
    __table_args__ = {"comment": "Intervention actions proposed by the recommender engine"}

    recommendation_id = Column(ForeignKey("recommendations.id", ondelete="CASCADE"), nullable=False, index=True, comment="Recommendation parent group reference")
    action_type = Column(String(100), nullable=False, comment="E.g. MED_ADJUSTMENT, FOLLOW_UP, HOME_NURSE")
    description = Column(Text, nullable=False, comment="Clinical intervention detail description")
    confidence_score = Column(Double, nullable=False, comment="Model confidence in action efficacy (0.0 - 1.0)")
    
    priority_score = Column(Double, nullable=True, comment="Priority score")
    urgency = Column(String(50), nullable=True, comment="Urgency level")
    expected_benefit = Column(Text, nullable=True, comment="Expected benefit details")
    intervention_window_hours = Column(Integer, nullable=True, comment="Intervention window in hours")

    recommendation = relationship("Recommendation", back_populates="actions")
    executions = relationship("RecommendationExecution", back_populates="action", cascade="all, delete-orphan")

class RecommendationExecution(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "recommendation_executions"
    __table_args__ = {"comment": "Tracking logs of executed clinical recommendations"}

    action_id = Column(ForeignKey("recommendation_actions.id", ondelete="CASCADE"), nullable=False, index=True, comment="Recommendation action reference")
    status = Column(String(50), default="pending", nullable=False, comment="pending, executed, ignored")
    executed_by_user_id = Column(ForeignKey("auth_users.id", ondelete="SET NULL"), nullable=True, index=True, comment="Physician/user performing the action")
    executed_at = Column(DateTime(timezone=True), nullable=True, comment="Time intervention was executed")

    action = relationship("RecommendationAction", back_populates="executions")

class ClinicalRule(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "clinical_rules"
    __table_args__ = {"comment": "Clinical decision support rules mapping thresholds to actions"}

    name = Column(String(100), unique=True, index=True, nullable=False, comment="Unique rule name")
    description = Column(Text, nullable=False, comment="Clinical description of the rule")
    rule_type = Column(String(50), nullable=False, comment="MEDICATION, VITALS, RISK, LIFESTYLE, LABS")
    version = Column(String(50), default="1.0.0", nullable=False, comment="Semantic version")
    is_active = Column(Boolean, default=True, nullable=False, comment="Active status")
    condition_json = Column(JSON, nullable=False, comment="Rule evaluation condition parameters")
    proposed_actions = Column(JSON, nullable=False, comment="Intervention action templates")
    guideline_mapping = Column(String(255), nullable=True, comment="Guideline references")
    evidence_reference = Column(Text, nullable=True, comment="Clinical references or DOIs")

class RecommendationHistory(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "recommendation_history"
    __table_args__ = {"comment": "Archived snapshot histories of clinical recommendations and outcomes"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    recommendation_id = Column(ForeignKey("recommendations.id", ondelete="CASCADE"), nullable=False, index=True, comment="Recommendation reference")
    recommendation_version = Column(String(50), nullable=False, comment="Recommendation engine version")
    prediction_version = Column(String(50), nullable=True, comment="Active prediction model version")
    explanation_version = Column(String(50), nullable=True, comment="Explainability model version")
    rule_version = Column(String(50), nullable=True, comment="Clinical rule version evaluated")
    status = Column(String(50), nullable=False, comment="Status history snapshot")
    clinical_notes = Column(Text, nullable=True, comment="Clinician notes")
    risk_before = Column(Double, nullable=True, comment="Patient risk score prior to action")
    risk_after = Column(Double, nullable=True, comment="Patient risk score after action")
    outcome_status = Column(String(50), nullable=True, comment="E.g. improved, deteriorated, stable")
    outcome_timeline = Column(JSON, nullable=True, comment="Outcomes tracking trajectory data")
    timestamp = Column(DateTime(timezone=True), nullable=False, comment="Time event was logged")

    patient = relationship("Patient")
    recommendation = relationship("Recommendation", back_populates="history")
