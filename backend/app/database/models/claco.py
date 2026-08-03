from sqlalchemy import Column, String, ForeignKey, DateTime, Integer, JSON, Double, Boolean
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class ClacoLearningPolicy(Base, UUIDMixin, TimestampMixin):
    """
    Holds versioned adaptive policy configurations and model parameters.
    """
    __tablename__ = "claco_learning_policies"
    __table_args__ = {"comment": "CLACO decision support policies"}

    version = Column(String(50), unique=True, nullable=False, comment="E.g. v1.2.0")
    is_active = Column(Boolean, default=False, nullable=False, comment="Currently deployed policy indicator")
    weights = Column(JSON, nullable=False, comment="JSON parameters/weights dictionary")

    histories = relationship("ClacoPolicyHistory", back_populates="policy", cascade="all, delete-orphan")


class ClacoPolicyHistory(Base, UUIDMixin, TimestampMixin):
    """
    Audit log of deployed, simulated, or rolled-back policy versions.
    """
    __tablename__ = "claco_policy_history"
    __table_args__ = {"comment": "Policy deployment lifecycle history"}

    policy_id = Column(ForeignKey("claco_learning_policies.id", ondelete="CASCADE"), nullable=False, index=True)
    action = Column(String(50), nullable=False, comment="E.g. DEPLOY, ROLLBACK, FREEZE")
    reason = Column(String(255), nullable=True)

    policy = relationship("ClacoLearningPolicy", back_populates="histories")


class ClacoRewardHistory(Base, UUIDMixin, TimestampMixin):
    """
    Outcome-based rewards compiled for model updates.
    """
    __tablename__ = "claco_reward_history"
    __table_args__ = {"comment": "Calculated reinforcement learning reward logs"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True)
    reward_type = Column(String(100), nullable=False, comment="E.g. DISCHARGE_STABILIZATION, ADHERENCE")
    value = Column(Double, nullable=False, comment="Numerical reward value")
    components = Column(JSON, nullable=False, comment="Breakdown: {risk_reduction: 0.5, acceptance: 1.0}")


class ClacoFeedbackLog(Base, UUIDMixin, TimestampMixin):
    """
    Human-in-the-loop signals: clinician accept/reject logs.
    """
    __tablename__ = "claco_feedback_logs"
    __table_args__ = {"comment": "Clinician interaction and review feedback logs"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True)
    feedback_source = Column(String(50), nullable=False, comment="E.g. CLINICIAN, DIGITAL_TWIN")
    action = Column(String(100), nullable=False, comment="E.g. ACCEPT_RECOMMENDATION, EDIT_ONTOLOGY")
    details = Column(JSON, nullable=False, comment="Parameters of the interaction")


class ClacoOutcomeHistory(Base, UUIDMixin, TimestampMixin):
    """
    EHR outcomes: readmissions, adherence trends, stabilization cycles.
    """
    __tablename__ = "claco_outcome_history"
    __table_args__ = {"comment": "Real-world patient outcome chronicles"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True)
    stabilization_time_days = Column(Double, nullable=False)
    readmitted = Column(Boolean, default=False, nullable=False)
    adherence_rate = Column(Double, default=1.0, nullable=False)
    lifestyle_score = Column(Double, default=0.8, nullable=False)


class ClacoLearningMetric(Base, UUIDMixin, TimestampMixin):
    """
    Performance logs: learning curves, rewards convergence.
    """
    __tablename__ = "claco_learning_metrics"
    __table_args__ = {"comment": "Training convergence and efficiency metrics"}

    policy_version = Column(String(50), nullable=False)
    learning_rate = Column(Double, nullable=False)
    loss = Column(Double, nullable=False)
    reward_convergence = Column(Double, nullable=False)


class ClacoOptimizationHistory(Base, UUIDMixin, TimestampMixin):
    """
    Parameters optimization history (Bayesian iterations, RL state visits).
    """
    __tablename__ = "claco_optimization_history"
    __table_args__ = {"comment": "Adaptive optimization parameters evolution"}

    backend_type = Column(String(50), nullable=False, comment="E.g. RL, BANDITS, BAYESIAN")
    iteration = Column(Integer, nullable=False)
    best_score = Column(Double, nullable=False)
