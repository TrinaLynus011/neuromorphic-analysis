from uuid import UUID
from datetime import datetime, timezone
from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_

from app.repositories.base import BaseRepository
from app.database.models.research import (
    Experiment,
    DatasetVersion,
    ModelVersion,
    ExperimentRun,
    ExperimentMetric,
    TrainingRun,
    EvaluationRun,
    ModelBenchmark,
    StatisticalValidation,
    ExplainabilityEvaluation,
    InterventionEvaluation
)

class ResearchRepository:
    """Repository class managing research and experiment tracking models in database."""
    
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_experiment_by_id(self, id: UUID) -> Optional[Experiment]:
        query = select(Experiment).filter(Experiment.id == id)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def get_experiment_by_name(self, name: str) -> Optional[Experiment]:
        query = select(Experiment).filter(Experiment.name == name)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def list_experiments(self, limit: int = 100, offset: int = 0) -> List[Experiment]:
        query = select(Experiment).limit(limit).offset(offset)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_experiment(self, experiment: Experiment) -> Experiment:
        self.session.add(experiment)
        await self.session.flush()
        return experiment

    async def get_dataset_version_by_id(self, id: UUID) -> Optional[DatasetVersion]:
        query = select(DatasetVersion).filter(DatasetVersion.id == id)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def get_dataset_version(self, experiment_id: UUID, version_string: str) -> Optional[DatasetVersion]:
        query = select(DatasetVersion).filter(
            and_(
                DatasetVersion.experiment_id == experiment_id,
                DatasetVersion.version_string == version_string
            )
        )
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_dataset_version(self, dataset_version: DatasetVersion) -> DatasetVersion:
        self.session.add(dataset_version)
        await self.session.flush()
        return dataset_version

    async def get_model_version_by_id(self, id: UUID) -> Optional[ModelVersion]:
        query = select(ModelVersion).filter(ModelVersion.id == id)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def get_model_version(self, experiment_id: UUID, version_string: str) -> Optional[ModelVersion]:
        query = select(ModelVersion).filter(
            and_(
                ModelVersion.experiment_id == experiment_id,
                ModelVersion.version_string == version_string
            )
        )
        result = await self.session.execute(query)
        return result.scalars().first()

    async def list_model_versions(self, limit: int = 100) -> List[ModelVersion]:
        query = select(ModelVersion).order_by(ModelVersion.created_at.desc()).limit(limit)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_model_version(self, model_version: ModelVersion) -> ModelVersion:
        self.session.add(model_version)
        await self.session.flush()
        return model_version

    async def get_experiment_run_by_id(self, id: UUID) -> Optional[ExperimentRun]:
        query = select(ExperimentRun).filter(ExperimentRun.id == id)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_experiment_run(self, run: ExperimentRun) -> ExperimentRun:
        self.session.add(run)
        await self.session.flush()
        return run

    async def save_metric(self, metric: ExperimentMetric) -> ExperimentMetric:
        self.session.add(metric)
        await self.session.flush()
        return metric

    async def save_training_run(self, training_run: TrainingRun) -> TrainingRun:
        self.session.add(training_run)
        await self.session.flush()
        return training_run

    async def save_evaluation_run(self, evaluation_run: EvaluationRun) -> EvaluationRun:
        self.session.add(evaluation_run)
        await self.session.flush()
        return evaluation_run

    async def get_run_metrics(self, run_id: UUID) -> List[ExperimentMetric]:
        query = select(ExperimentMetric).filter(ExperimentMetric.run_id == run_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_benchmark(self, benchmark: ModelBenchmark) -> ModelBenchmark:
        self.session.add(benchmark)
        await self.session.flush()
        return benchmark

    async def get_benchmarks(self, experiment_id: UUID) -> List[ModelBenchmark]:
        query = select(ModelBenchmark).filter(ModelBenchmark.experiment_id == experiment_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_statistical_validation(self, stat_val: StatisticalValidation) -> StatisticalValidation:
        self.session.add(stat_val)
        await self.session.flush()
        return stat_val

    async def get_statistical_validations(self, experiment_id: UUID) -> List[StatisticalValidation]:
        query = select(StatisticalValidation).filter(StatisticalValidation.experiment_id == experiment_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_explainability_evaluation(self, exp_eval: ExplainabilityEvaluation) -> ExplainabilityEvaluation:
        self.session.add(exp_eval)
        await self.session.flush()
        return exp_eval

    async def get_explainability_evaluations(self, experiment_id: UUID) -> List[ExplainabilityEvaluation]:
        query = select(ExplainabilityEvaluation).filter(ExplainabilityEvaluation.experiment_id == experiment_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_intervention_evaluation(self, int_eval: InterventionEvaluation) -> InterventionEvaluation:
        self.session.add(int_eval)
        await self.session.flush()
        return int_eval

    async def get_intervention_evaluations(self, experiment_id: UUID) -> List[InterventionEvaluation]:
        query = select(InterventionEvaluation).filter(InterventionEvaluation.experiment_id == experiment_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())
