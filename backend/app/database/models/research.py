from sqlalchemy import Column, String, ForeignKey, DateTime, Double, Integer, JSON, Text
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class Experiment(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "research_experiments"
    __table_args__ = {"comment": "Research experiments testing readmission prediction frameworks"}

    name = Column(String(100), unique=True, index=True, nullable=False, comment="Experiment name")
    description = Column(Text, nullable=True, comment="Scientific objective overview")
    created_by_user_id = Column(ForeignKey("auth_users.id", ondelete="SET NULL"), nullable=True, index=True, comment="User reference")

    dataset_versions = relationship("DatasetVersion", back_populates="experiment", cascade="all, delete-orphan")
    model_versions = relationship("ModelVersion", back_populates="experiment", cascade="all, delete-orphan")
    runs = relationship("ExperimentRun", back_populates="experiment", cascade="all, delete-orphan")

class DatasetVersion(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "research_dataset_versions"
    __table_args__ = {"comment": "Version-controlled patient baseline datasets used in experiments"}

    experiment_id = Column(ForeignKey("research_experiments.id", ondelete="CASCADE"), nullable=False, index=True, comment="Experiment reference")
    version_string = Column(String(50), nullable=False, comment="E.g. v1.0.0, cohort_2026")
    file_path = Column(String(255), nullable=False, comment="Storage path or registry URI")
    record_count = Column(Integer, nullable=False, comment="Total patient records inside the dataset")
    metadata_json = Column(JSON, default=dict, nullable=True, comment="Dynamic details, e.g. age splits, gender stats")

    experiment = relationship("Experiment", back_populates="dataset_versions")
    runs = relationship("ExperimentRun", foreign_keys="[ExperimentRun.dataset_version_id]", back_populates="dataset_version")
    eval_runs = relationship("EvaluationRun", back_populates="test_dataset_version")

class ModelVersion(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "research_model_versions"
    __table_args__ = {"comment": "Version-controlled SNN or classical model binaries"}

    experiment_id = Column(ForeignKey("research_experiments.id", ondelete="CASCADE"), nullable=False, index=True, comment="Experiment reference")
    version_string = Column(String(50), nullable=False, comment="Model version string identifier")
    model_path = Column(String(255), nullable=False, comment="Artifact path or registry URL")
    framework = Column(String(50), nullable=False, comment="E.g. PyTorch Norse, SpikingJelly, XGBoost")
    performance_metrics = Column(JSON, default=dict, nullable=True, comment="Offline validation scores, e.g. baseline AUROC")

    experiment = relationship("Experiment", back_populates="model_versions")
    runs = relationship("ExperimentRun", back_populates="model_version")

class ExperimentRun(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "research_experiment_runs"
    __table_args__ = {"comment": "Execution runs evaluating a model version on a dataset version"}

    experiment_id = Column(ForeignKey("research_experiments.id", ondelete="CASCADE"), nullable=False, index=True, comment="Experiment reference")
    dataset_version_id = Column(ForeignKey("research_dataset_versions.id", ondelete="RESTRICT"), nullable=False, index=True, comment="Dataset version reference")
    model_version_id = Column(ForeignKey("research_model_versions.id", ondelete="RESTRICT"), nullable=False, index=True, comment="Model version reference")
    status = Column(String(50), default="running", nullable=False, comment="running, completed, failed")
    started_at = Column(DateTime(timezone=True), nullable=False, comment="Run start time")
    completed_at = Column(DateTime(timezone=True), nullable=True, comment="Run completion time")

    experiment = relationship("Experiment", back_populates="runs")
    dataset_version = relationship("DatasetVersion", foreign_keys=[dataset_version_id], back_populates="runs")
    model_version = relationship("ModelVersion", back_populates="runs")
    metrics = relationship("ExperimentMetric", back_populates="run", cascade="all, delete-orphan")
    training_run = relationship("TrainingRun", uselist=False, back_populates="run", cascade="all, delete-orphan")
    evaluation_run = relationship("EvaluationRun", uselist=False, back_populates="run", cascade="all, delete-orphan")

class ExperimentMetric(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "research_experiment_metrics"
    __table_args__ = {"comment": "Logged numerical metrics for experiment runs"}

    run_id = Column(ForeignKey("research_experiment_runs.id", ondelete="CASCADE"), nullable=False, index=True, comment="Experiment run reference")
    metric_name = Column(String(100), index=True, nullable=False, comment="E.g. validation_loss, accuracy, F1")
    value = Column(Double, nullable=False, comment="Numerical value logged")

    run = relationship("ExperimentRun", back_populates="metrics")

class TrainingRun(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "research_training_runs"
    __table_args__ = {"comment": "Specific model training logs and hyperparameters"}

    run_id = Column(ForeignKey("research_experiment_runs.id", ondelete="CASCADE"), unique=True, nullable=False, index=True, comment="Experiment run reference")
    hyperparameters = Column(JSON, default=dict, nullable=True, comment="E.g. learning_rate, batch_size")
    epochs = Column(Integer, nullable=False, comment="Total training epochs run")
    final_loss = Column(Double, nullable=True, comment="Final training loss value")

    run = relationship("ExperimentRun", back_populates="training_run")

class EvaluationRun(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "research_evaluation_runs"
    __table_args__ = {"comment": "Post-training evaluation performance metrics"}

    run_id = Column(ForeignKey("research_experiment_runs.id", ondelete="CASCADE"), unique=True, nullable=False, index=True, comment="Experiment run reference")
    test_dataset_version_id = Column(ForeignKey("research_dataset_versions.id", ondelete="RESTRICT"), nullable=False, index=True, comment="Test dataset reference")
    confusion_matrix = Column(JSON, nullable=True, comment="JSON confusion matrix dict")
    auroc = Column(Double, nullable=True, comment="Area under ROC curve")
    auprc = Column(Double, nullable=True, comment="Area under Precision-Recall curve")

    run = relationship("ExperimentRun", back_populates="evaluation_run")
    test_dataset_version = relationship("DatasetVersion", back_populates="eval_runs")

class ModelBenchmark(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "research_model_benchmarks"
    __table_args__ = {"comment": "Model performance benchmark metrics"}

    experiment_id = Column(ForeignKey("research_experiments.id", ondelete="CASCADE"), nullable=False, index=True, comment="Experiment reference")
    architecture_type = Column(String(50), nullable=False, comment="E.g. Logistic Regression, Random Forest")
    metrics = Column(JSON, default=dict, nullable=False, comment="E.g. accuracy, precision, recall, f1, roc_auc, pr_auc, brier_score")
    efficiency = Column(JSON, default=dict, nullable=False, comment="E.g. training_time, inference_latency, memory_usage, cpu_utilization")

    experiment = relationship("Experiment")

class StatisticalValidation(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "research_statistical_validations"
    __table_args__ = {"comment": "Statistical analysis and significance validation results"}

    experiment_id = Column(ForeignKey("research_experiments.id", ondelete="CASCADE"), nullable=False, index=True, comment="Experiment reference")
    paired_comparisons = Column(JSON, default=dict, nullable=False, comment="E.g. McNemar test statistics, Wilcoxon signed-rank")
    bootstrap_results = Column(JSON, default=dict, nullable=False, comment="E.g. metric confidence intervals")
    cv_variance_summary = Column(JSON, default=dict, nullable=False, comment="Cross-validation statistics & fold variances")

    experiment = relationship("Experiment")

class ExplainabilityEvaluation(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "research_explainability_evaluations"
    __table_args__ = {"comment": "Robustness and fidelity checks of SHAP explanation models"}

    experiment_id = Column(ForeignKey("research_experiments.id", ondelete="CASCADE"), nullable=False, index=True, comment="Experiment reference")
    shap_stability_score = Column(Double, nullable=False, comment="SHAP value stability index")
    temporal_consistency = Column(Double, nullable=False, comment="SHAP stability over patient timeline")
    counterfactual_stability = Column(Double, nullable=False, comment="Consistency in counterfactual shifts")
    clinical_fidelity_score = Column(Double, nullable=False, comment="Adherence of explanation drivers to clinical rules")
    explanation_latency_ms = Column(Double, nullable=False, comment="Average time to generate explanations")

    experiment = relationship("Experiment")

class InterventionEvaluation(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "research_intervention_evaluations"
    __table_args__ = {"comment": "Clinical utility and outcome scoring logs"}

    experiment_id = Column(ForeignKey("research_experiments.id", ondelete="CASCADE"), nullable=False, index=True, comment="Experiment reference")
    intervention_success_rate = Column(Double, nullable=False, comment="Ratio of improved outcomes")
    time_to_stabilization_hours = Column(Double, nullable=False, comment="Average time for vitals to normalize")
    recommendation_acceptance_rate = Column(Double, nullable=False, comment="Ratio of approved recommendations")
    clinical_benefit_score = Column(Double, nullable=False, comment="Composite cost-benefit clinical score")
    precision_at_k = Column(JSON, default=dict, nullable=False, comment="Precision metrics at top K priorities")

    experiment = relationship("Experiment")
