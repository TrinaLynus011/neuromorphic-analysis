from uuid import UUID
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.database.models.research import (
    Experiment, DatasetVersion, ModelVersion, ExperimentRun, ExperimentMetric
)
from app.repositories.research_repo import ResearchRepository
from app.core.logging.logger import logger

class ResearchService:
    """Research Service managing reproducibility, experiments, and model registries."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = ResearchRepository(session)

    async def log_experiment(self, name: str, description: str, parameters: dict) -> Dict[str, Any]:
        """Logs and registers research experiment parameters and configurations."""
        existing = await self.repo.get_experiment_by_name(name)
        if existing:
            logger.info("Experiment already exists", name=name)
            return {
                "experiment_id": str(existing.id),
                "name": existing.name,
                "status": "exists",
                "registered_at": existing.created_at.isoformat()
            }
            
        exp = Experiment(
            name=name,
            description=description
        )
        exp = await self.repo.save_experiment(exp)
        logger.info("Created research experiment", name=name, id=str(exp.id))
        return {
            "experiment_id": str(exp.id),
            "name": name,
            "status": "active",
            "registered_at": exp.created_at.isoformat()
        }

    async def log_metrics(self, run_id: UUID, metrics: Dict[str, float]) -> Dict[str, Any]:
        """Logs computational performance indicators (e.g. AUROC, AUPRC, F1)."""
        logged_metrics = []
        for name, val in metrics.items():
            metric = ExperimentMetric(
                run_id=run_id,
                metric_name=name,
                value=float(val)
            )
            await self.repo.save_metric(metric)
            logged_metrics.append({"metric": name, "value": val})
            
        logger.info("Recorded evaluation metrics for run", run_id=str(run_id), count=len(metrics))
        return {
            "run_id": str(run_id),
            "metrics": logged_metrics,
            "recorded": True
        }

    async def register_model(self, experiment_id: UUID, version: str, framework: str, path: str, metrics: dict) -> Dict[str, Any]:
        """Model Registry: tracks version hashes and architecture types."""
        model_ver = ModelVersion(
            experiment_id=experiment_id,
            version_string=version,
            model_path=path,
            framework=framework,
            performance_metrics=metrics
        )
        model_ver = await self.repo.save_model_version(model_ver)
        return {
            "model_version_id": str(model_ver.id),
            "experiment_id": str(experiment_id),
            "version": version,
            "model_path": path,
            "registered_at": model_ver.created_at.isoformat()
        }

    async def register_dataset_version(self, experiment_id: UUID, version: str, path: str, record_count: int, metadata: dict) -> Dict[str, Any]:
        """Tracks immutable dataset splits to ensure research reproducibility."""
        dataset_ver = DatasetVersion(
            experiment_id=experiment_id,
            version_string=version,
            file_path=path,
            record_count=record_count,
            metadata_json=metadata
        )
        dataset_ver = await self.repo.save_dataset_version(dataset_ver)
        return {
            "dataset_version_id": str(dataset_ver.id),
            "experiment_id": str(experiment_id),
            "version": version,
            "registered_at": dataset_ver.created_at.isoformat()
        }

    async def fetch_reproducibility_metadata(self, run_id: UUID) -> Dict[str, Any]:
        """Compiles complete execution parameter list for a specific research run."""
        run = await self.repo.get_experiment_run_by_id(run_id)
        if not run:
            raise ValueError(f"Experiment run {run_id} not found.")

        metrics = await self.repo.get_run_metrics(run_id)
        metrics_dict = {m.metric_name: m.value for m in metrics}

        return {
            "run_id": str(run.id),
            "experiment_id": str(run.experiment_id),
            "dataset_version_id": str(run.dataset_version_id),
            "model_version_id": str(run.model_version_id),
            "status": run.status,
            "started_at": run.started_at.isoformat() if run.started_at else None,
            "completed_at": run.completed_at.isoformat() if run.completed_at else None,
            "metrics": metrics_dict
        }
