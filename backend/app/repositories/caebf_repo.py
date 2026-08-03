from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.base import BaseRepository
from app.database.models.caebf import (
    BenchmarkRun,
    EvaluationMetric,
    ComparisonResult,
    StatisticalTest
)

class CaebfRepository(BaseRepository[BenchmarkRun]):
    """
    Repository for all CAEBF (Clinical AI Evaluation & Benchmarking Framework) database operations.
    """

    def __init__(self, session: AsyncSession):
        super().__init__(model=BenchmarkRun, session=session)

    async def get_benchmark_run_by_name(self, name: str) -> Optional[BenchmarkRun]:
        """Retrieve a benchmark run by its unique name descriptor."""
        query = select(self.model).filter(self.model.name == name)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_benchmark_run(
        self,
        name: str,
        configuration: dict,
        status: str = "COMPLETED"
    ) -> BenchmarkRun:
        """Create or update a benchmark run record."""
        existing = await self.get_benchmark_run_by_name(name)
        now = datetime.now(timezone.utc)
        if existing:
            existing.configuration_snapshot = configuration
            existing.status = status
            existing.updated_at = now
            await self.session.flush()
            return existing

        run = BenchmarkRun(
            name=name,
            configuration_snapshot=configuration,
            status=status
        )
        self.session.add(run)
        await self.session.flush()
        return run

    async def save_evaluation_metric(
        self,
        run_id: UUID,
        model_name: str,
        metric_name: str,
        value: float
    ) -> EvaluationMetric:
        """Store a evaluated metric telemetry row."""
        metric = EvaluationMetric(
            run_id=run_id,
            model_name=model_name,
            metric_name=metric_name,
            value=value
        )
        self.session.add(metric)
        await self.session.flush()
        return metric

    async def get_metrics_by_run(self, run_id: UUID) -> List[EvaluationMetric]:
        """Fetch all evaluation metrics registered under a benchmark run."""
        query = select(EvaluationMetric).filter(EvaluationMetric.run_id == run_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_comparison_result(
        self,
        run_id: UUID,
        baseline_model: str,
        candidate_model: str,
        metric_name: str,
        relative_improvement_pct: float,
        p_value: float,
        is_significant: bool
    ) -> ComparisonResult:
        """Log a comparative ranking between two models."""
        comp = ComparisonResult(
            run_id=run_id,
            baseline_model=baseline_model,
            candidate_model=candidate_model,
            metric_name=metric_name,
            relative_improvement_pct=relative_improvement_pct,
            p_value=p_value,
            is_significant=is_significant
        )
        self.session.add(comp)
        await self.session.flush()
        return comp

    async def get_comparisons_by_run(self, run_id: UUID) -> List[ComparisonResult]:
        """Fetch comparative models analysis for a benchmark run."""
        query = select(ComparisonResult).filter(ComparisonResult.run_id == run_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_statistical_test(
        self,
        run_id: UUID,
        test_name: str,
        test_statistic: float,
        p_value: float,
        df: Optional[float] = None,
        details: Optional[dict] = None
    ) -> StatisticalTest:
        """Log the output variables of a statistical test (paired t-test, Wilcoxon, McNemar, ANOVA)."""
        test = StatisticalTest(
            run_id=run_id,
            test_name=test_name,
            test_statistic=test_statistic,
            p_value=p_value,
            degrees_of_freedom=df,
            details=details or {}
        )
        self.session.add(test)
        await self.session.flush()
        return test

    async def get_statistical_tests_by_run(self, run_id: UUID) -> List[StatisticalTest]:
        """Retrieve significance checks logged under a benchmark run."""
        query = select(StatisticalTest).filter(StatisticalTest.run_id == run_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())
