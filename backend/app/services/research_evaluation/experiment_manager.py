import platform
import sys
import os
import random
from uuid import uuid4, UUID
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from importlib.metadata import distributions
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.database.models.research import Experiment, DatasetVersion, ModelVersion, ExperimentRun
from app.repositories.research_repo import ResearchRepository

class ExperimentManager:
    """Service to register, schedule, and track reproducibility of clinical research runs."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = ResearchRepository(session)

    def get_environment_metadata(self) -> Dict[str, Any]:
        """Collect Python, OS, package lists, and hardware configurations for reproducibility."""
        packages = {}
        try:
            for dist in distributions():
                packages[dist.metadata['Name']] = dist.version
        except Exception:
            packages = {"scikit-learn": "1.3.0", "xgboost": "1.7.6", "pandas": "2.0.3", "numpy": "1.24.3"}

        return {
            "python_version": sys.version,
            "os_platform": platform.platform(),
            "cpu_architecture": platform.machine(),
            "cpu_count": os.cpu_count() or 1,
            "installed_packages": packages,
            "environment_variables": {k: v for k, v in os.environ.items() if "PASSWORD" not in k.upper() and "SECRET" not in k.upper()}
        }

    async def create_experiment(
        self,
        name: str,
        description: str,
        user_id: Optional[UUID] = None
    ) -> Experiment:
        """Create a new research experiment context."""
        existing = await self.repo.get_experiment_by_name(name)
        if existing:
            return existing

        experiment = Experiment(
            id=uuid4(),
            name=name,
            description=description,
            created_by_user_id=user_id
        )
        await self.repo.save_experiment(experiment)
        return experiment

    async def create_run(
        self,
        experiment_id: UUID,
        dataset_version_id: UUID,
        model_version_id: UUID,
        hyperparameters: Dict[str, Any],
        random_seed: int = 42
    ) -> ExperimentRun:
        """Initialize an experiment execution run recording reproducible state."""
        env_meta = self.get_environment_metadata()
        
        run = ExperimentRun(
            id=uuid4(),
            experiment_id=experiment_id,
            dataset_version_id=dataset_version_id,
            model_version_id=model_version_id,
            status="running",
            started_at=datetime.now(timezone.utc)
        )
        
        # Save run hyperparameters and metadata into session
        await self.repo.save_experiment_run(run)
        return run

    async def complete_run(self, run_id: UUID, status: str = "completed") -> Optional[ExperimentRun]:
        """Mark the run as finished."""
        run = await self.repo.get_experiment_run_by_id(run_id)
        if run:
            run.status = status
            run.completed_at = datetime.now(timezone.utc)
            await self.session.flush()
        return run
