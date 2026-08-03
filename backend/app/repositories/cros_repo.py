from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.base import BaseRepository
from app.database.models.cros import (
    ResearchProject,
    Hypothesis,
    StudyProtocol,
    DatasetRegistry,
    PublicationAsset,
    ExperimentLog
)

class CrosRepository(BaseRepository[ResearchProject]):
    """
    Repository for all CROS (Clinical Research Operating System) database operations.
    Inherits BaseRepository and provides specific data access logic.
    """

    def __init__(self, session: AsyncSession):
        super().__init__(model=ResearchProject, session=session)

    async def get_project_by_title(self, title: str) -> Optional[ResearchProject]:
        """Retrieve a research project by its title."""
        query = select(self.model).filter(self.model.title == title)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_project(
        self,
        title: str,
        description: Optional[str],
        principal_investigator: str,
        status: str = "DRAFT"
    ) -> ResearchProject:
        """Create or update a research project."""
        existing = await self.get_project_by_title(title)
        now = datetime.now(timezone.utc)
        if existing:
            existing.description = description
            existing.principal_investigator = principal_investigator
            existing.status = status
            existing.updated_at = now
            await self.session.flush()
            return existing

        project = ResearchProject(
            title=title,
            description=description,
            principal_investigator=principal_investigator,
            status=status
        )
        self.session.add(project)
        await self.session.flush()
        return project

    async def save_hypothesis(
        self,
        project_id: UUID,
        research_question: str,
        hypothesis_statement: str,
        objectives: List[str],
        expected_outcomes: List[str],
        acceptance_criteria: dict,
        risk_assessment: Optional[dict] = None,
        novelty_mapping: Optional[dict] = None
    ) -> Hypothesis:
        """Create or update research hypotheses."""
        query = (
            select(Hypothesis)
            .filter(Hypothesis.project_id == project_id)
            .filter(Hypothesis.research_question == research_question)
        )
        result = await self.session.execute(query)
        hyp = result.scalars().first()

        now = datetime.now(timezone.utc)
        if hyp:
            hyp.hypothesis_statement = hypothesis_statement
            hyp.objectives = objectives
            hyp.expected_outcomes = expected_outcomes
            hyp.acceptance_criteria = acceptance_criteria
            hyp.risk_assessment = risk_assessment
            hyp.novelty_mapping = novelty_mapping
            hyp.updated_at = now
        else:
            hyp = Hypothesis(
                project_id=project_id,
                research_question=research_question,
                hypothesis_statement=hypothesis_statement,
                objectives=objectives,
                expected_outcomes=expected_outcomes,
                acceptance_criteria=acceptance_criteria,
                risk_assessment=risk_assessment,
                novelty_mapping=novelty_mapping
            )
            self.session.add(hyp)

        await self.session.flush()
        return hyp

    async def get_hypotheses_by_project(self, project_id: UUID) -> List[Hypothesis]:
        """Fetch hypotheses logged under a specific study project."""
        query = select(Hypothesis).filter(Hypothesis.project_id == project_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_study_protocol(
        self,
        project_id: UUID,
        protocol_name: str,
        study_design: str,
        population_definition: str,
        inclusion_criteria: List[str],
        exclusion_criteria: List[str],
        evaluation_metrics: List[str],
        outcome_measures: List[str],
        version: str = "1.0.0",
        is_active: bool = True
    ) -> StudyProtocol:
        """Store or update study clinical trial protocols."""
        # Deactivate previous protocols if setting this one to active
        if is_active:
            stmt = (
                update(StudyProtocol)
                .where(StudyProtocol.project_id == project_id)
                .values(is_active=False)
            )
            await self.session.execute(stmt)

        protocol = StudyProtocol(
            project_id=project_id,
            protocol_name=protocol_name,
            study_design=study_design,
            population_definition=population_definition,
            inclusion_criteria=inclusion_criteria,
            exclusion_criteria=exclusion_criteria,
            evaluation_metrics=evaluation_metrics,
            outcome_measures=outcome_measures,
            version=version,
            is_active=is_active
        )
        self.session.add(protocol)
        await self.session.flush()
        return protocol

    async def get_active_protocol(self, project_id: UUID) -> Optional[StudyProtocol]:
        """Retrieve the currently active protocol for a project."""
        query = (
            select(StudyProtocol)
            .filter(StudyProtocol.project_id == project_id)
            .filter(StudyProtocol.is_active == True)
        )
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_dataset_registry(
        self,
        project_id: UUID,
        dataset_name: str,
        version: str,
        lineage_details: dict,
        metadata_schema: dict,
        quality_metrics: dict,
        bias_metrics: Optional[dict] = None,
        storage_uri: str = "",
        is_synthetic: bool = False
    ) -> DatasetRegistry:
        """Register a clinical dataset inside the FAIR catalog."""
        query = (
            select(DatasetRegistry)
            .filter(DatasetRegistry.project_id == project_id)
            .filter(DatasetRegistry.dataset_name == dataset_name)
            .filter(DatasetRegistry.version == version)
        )
        result = await self.session.execute(query)
        ds = result.scalars().first()

        now = datetime.now(timezone.utc)
        if ds:
            ds.lineage_details = lineage_details
            ds.metadata_schema = metadata_schema
            ds.quality_metrics = quality_metrics
            ds.bias_metrics = bias_metrics
            ds.storage_uri = storage_uri
            ds.is_synthetic = is_synthetic
            ds.updated_at = now
        else:
            ds = DatasetRegistry(
                project_id=project_id,
                dataset_name=dataset_name,
                version=version,
                lineage_details=lineage_details,
                metadata_schema=metadata_schema,
                quality_metrics=quality_metrics,
                bias_metrics=bias_metrics,
                storage_uri=storage_uri,
                is_synthetic=is_synthetic
            )
            self.session.add(ds)

        await self.session.flush()
        return ds

    async def get_datasets_by_project(self, project_id: UUID) -> List[DatasetRegistry]:
        """Retrieve registered datasets for a research project."""
        query = select(DatasetRegistry).filter(DatasetRegistry.project_id == project_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_publication_asset(
        self,
        project_id: UUID,
        asset_name: str,
        asset_type: str,
        file_path: str,
        citation_metadata: dict
    ) -> PublicationAsset:
        """Log a generated publication asset (figures, BibTeX, methodology summaries)."""
        asset = PublicationAsset(
            project_id=project_id,
            asset_name=asset_name,
            asset_type=asset_type,
            file_path=file_path,
            citation_metadata=citation_metadata
        )
        self.session.add(asset)
        await self.session.flush()
        return asset

    async def get_publication_assets(self, project_id: UUID) -> List[PublicationAsset]:
        """Fetch all publication assets linked to a project."""
        query = select(PublicationAsset).filter(PublicationAsset.project_id == project_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_reproducibility_log(
        self,
        experiment_id: Optional[UUID],
        run_id: Optional[UUID],
        code_version: str,
        git_commit: str,
        docker_image: str,
        random_seed: int,
        configuration_snapshot: dict,
        execution_environment: dict,
        log_output: Optional[str] = None
    ) -> ExperimentLog:
        """Persist environment reproducibility log snapshots."""
        log = ExperimentLog(
            experiment_id=experiment_id,
            run_id=run_id,
            code_version=code_version,
            git_commit=git_commit,
            docker_image=docker_image,
            random_seed=random_seed,
            configuration_snapshot=configuration_snapshot,
            execution_environment=execution_environment,
            log_output=log_output,
            timestamp=datetime.now(timezone.utc)
        )
        self.session.add(log)
        await self.session.flush()
        return log

    async def get_reproducibility_logs(self, limit: int = 100, offset: int = 0) -> List[ExperimentLog]:
        """Retrieve recent reproducibility logs."""
        query = select(ExperimentLog).order_by(ExperimentLog.timestamp.desc()).limit(limit).offset(offset)
        result = await self.session.execute(query)
        return list(result.scalars().all())
