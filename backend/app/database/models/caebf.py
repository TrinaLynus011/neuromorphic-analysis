from sqlalchemy import Column, String, ForeignKey, DateTime, Integer, JSON, Double, Boolean, Text
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class BenchmarkRun(Base, UUIDMixin, TimestampMixin):
    """
    Registry for executed clinical AI benchmarking configurations.
    """
    __tablename__ = "benchmark_runs"
    __table_args__ = {"comment": "Registry for clinical AI benchmarking executions"}

    name = Column(String(100), unique=True, index=True, nullable=False)
    status = Column(String(50), default="RUNNING", nullable=False, comment="RUNNING, COMPLETED, FAILED")
    configuration_snapshot = Column(JSON, nullable=False, comment="JSON parameters used in evaluations")

    metrics = relationship("EvaluationMetric", back_populates="run", cascade="all, delete-orphan")
    comparisons = relationship("ComparisonResult", back_populates="run", cascade="all, delete-orphan")
    stats_tests = relationship("StatisticalTest", back_populates="run", cascade="all, delete-orphan")


class EvaluationMetric(Base, UUIDMixin, TimestampMixin):
    """
    Telemetry and performance outcomes recorded for models under a benchmarking run.
    """
    __tablename__ = "benchmark_evaluation_metrics"
    __table_args__ = {"comment": "Logged numerical parameters evaluated for models"}

    run_id = Column(ForeignKey("benchmark_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    model_name = Column(String(100), nullable=False)
    metric_name = Column(String(100), index=True, nullable=False, comment="E.g., AUROC, AUPRC, Latency, Drift")
    value = Column(Double, nullable=False)

    run = relationship("BenchmarkRun", back_populates="metrics")


class ComparisonResult(Base, UUIDMixin, TimestampMixin):
    """
    Model ranking, paired iterations, and comparative stats.
    """
    __tablename__ = "benchmark_comparison_results"
    __table_args__ = {"comment": "Comparison results comparing candidate model against baseline"}

    run_id = Column(ForeignKey("benchmark_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    baseline_model = Column(String(100), nullable=False)
    candidate_model = Column(String(100), nullable=False)
    metric_name = Column(String(100), nullable=False)
    relative_improvement_pct = Column(Double, nullable=False)
    p_value = Column(Double, nullable=False)
    is_significant = Column(Boolean, default=False, nullable=False)

    run = relationship("BenchmarkRun", back_populates="comparisons")


class StatisticalTest(Base, UUIDMixin, TimestampMixin):
    """
    Statistical significance tests outcomes (ANOVA, Wilcoxon, McNemar, paired t-test).
    """
    __tablename__ = "benchmark_statistical_tests"
    __table_args__ = {"comment": "Logged significance calculations for clinical AI evaluations"}

    run_id = Column(ForeignKey("benchmark_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    test_name = Column(String(100), nullable=False, comment="paired_t_test, wilcoxon, mcnemar, anova")
    test_statistic = Column(Double, nullable=False)
    p_value = Column(Double, nullable=False)
    degrees_of_freedom = Column(Double, nullable=True)
    details = Column(JSON, nullable=True, comment="Detailed statistical variables and contingency matrices")

    run = relationship("BenchmarkRun", back_populates="stats_tests")
