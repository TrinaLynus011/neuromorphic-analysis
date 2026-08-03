from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.base import BaseRepository
from app.database.models.sevf import (
    ValidationRun,
    StatisticalResult,
    AblationResult,
    EvidenceRegistry,
    ReproducibilityLog,
    ValidationPublicationAsset
)

class SevfRepository(BaseRepository[ValidationRun]):
    """
    Repository for all SEVF (Scientific Evidence & Validation Framework) database operations.
    """

    def __init__(self, session: AsyncSession):
        super().__init__(model=ValidationRun, session=session)

    async def get_run_by_id(self, run_id: UUID) -> Optional[ValidationRun]:
        """Fetch validation run by unique identifier."""
        query = select(self.model).filter(self.model.id == run_id)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_validation_run(
        self,
        project_name: str,
        config_snapshot: Optional[dict] = None,
        status: str = "COMPLETED"
    ) -> ValidationRun:
        """Create or update a validation run registry entry."""
        run = ValidationRun(
            project_name=project_name,
            config_snapshot=config_snapshot,
            status=status
        )
        self.session.add(run)
        await self.session.flush()
        return run

    async def save_statistical_result(
        self,
        run_id: UUID,
        test_name: str,
        p_value: float,
        statistic_value: float,
        ci_lower: float,
        ci_upper: float,
        effect_size: float,
        is_significant: bool,
        statistical_power: float
    ) -> StatisticalResult:
        """Store statistical significance details for a run."""
        res = StatisticalResult(
            run_id=run_id,
            test_name=test_name,
            p_value=p_value,
            statistic_value=statistic_value,
            ci_lower=ci_lower,
            ci_upper=ci_upper,
            effect_size=effect_size,
            is_significant=is_significant,
            statistical_power=statistical_power
        )
        self.session.add(res)
        await self.session.flush()
        return res

    async def get_statistical_results(self, run_id: UUID) -> List[StatisticalResult]:
        """Fetch all statistical test outputs for a validation run."""
        query = select(StatisticalResult).filter(StatisticalResult.run_id == run_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_ablation_result(
        self,
        run_id: UUID,
        configuration_name: str,
        auc: float,
        accuracy: float,
        recall: float,
        contribution_pct: float
    ) -> AblationResult:
        """Log multi-module ablation trial outcome."""
        res = AblationResult(
            run_id=run_id,
            configuration_name=configuration_name,
            auc=auc,
            accuracy=accuracy,
            recall=recall,
            contribution_pct=contribution_pct
        )
        self.session.add(res)
        await self.session.flush()
        return res

    async def get_ablation_results(self, run_id: UUID) -> List[AblationResult]:
        """Fetch step-wise ablation trial scores for a validation run."""
        query = select(AblationResult).filter(AblationResult.run_id == run_id).order_by(AblationResult.created_at.asc())
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_evidence_registry(
        self,
        run_id: UUID,
        evidence_type: str,
        title: str,
        summary: Optional[str],
        patent_readiness_score: float,
        publication_readiness_score: float
    ) -> EvidenceRegistry:
        """Log publication and patent readiness scores for a validation run."""
        ev = EvidenceRegistry(
            run_id=run_id,
            evidence_type=evidence_type,
            title=title,
            summary=summary,
            patent_readiness_score=patent_readiness_score,
            publication_readiness_score=publication_readiness_score
        )
        self.session.add(ev)
        await self.session.flush()
        return ev

    async def save_reproducibility_log(
        self,
        run_id: UUID,
        dataset_version: str,
        random_seed: int,
        python_version: str,
        dependencies_hash: str,
        repeatability_verified: bool = True
    ) -> ReproducibilityLog:
        """Log seed configuration and environment dependency states."""
        log = ReproducibilityLog(
            run_id=run_id,
            dataset_version=dataset_version,
            random_seed=random_seed,
            python_version=python_version,
            dependencies_hash=dependencies_hash,
            repeatability_verified=repeatability_verified
        )
        self.session.add(log)
        await self.session.flush()
        return log

    async def get_reproducibility_logs(self, run_id: UUID) -> List[ReproducibilityLog]:
        """Fetch verification logs registered under a run."""
        query = select(ReproducibilityLog).filter(ReproducibilityLog.run_id == run_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_publication_asset(
        self,
        run_id: UUID,
        asset_name: str,
        asset_type: str,
        storage_path: Optional[str] = None,
        raw_content: Optional[str] = None
    ) -> ValidationPublicationAsset:
        """Register SVG or LaTeX table script string in database."""
        asset = ValidationPublicationAsset(
            run_id=run_id,
            asset_name=asset_name,
            asset_type=asset_type,
            storage_path=storage_path,
            raw_content=raw_content
        )
        self.session.add(asset)
        await self.session.flush()
        return asset

    async def get_publication_assets(self, run_id: UUID) -> List[ValidationPublicationAsset]:
        """Retrieve registered LaTeX or SVG figures for a validation run."""
        query = select(ValidationPublicationAsset).filter(ValidationPublicationAsset.run_id == run_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())
