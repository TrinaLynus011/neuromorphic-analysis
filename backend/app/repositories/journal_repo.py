from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.base import BaseRepository
from app.database.models.journal import (
    JournalProject,
    JournalManuscript,
    ExtendedExperiment,
    LiteraturePaper,
    SupplementaryAsset,
    JournalRevisionHistory,
    ReviewerResponse
)

class JournalRepository(BaseRepository[JournalProject]):
    """
    Repository for all ARJPF (Advanced Research & Journal Publication Framework) database operations.
    """

    def __init__(self, session: AsyncSession):
        super().__init__(model=JournalProject, session=session)

    async def get_project_by_title(self, title: str) -> Optional[JournalProject]:
        """Retrieve a journal project by its title."""
        query = select(self.model).filter(self.model.title == title)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_project(
        self,
        title: str,
        principal_investigator: str,
        description: Optional[str] = None,
        status: str = "DRAFT"
    ) -> JournalProject:
        """Create or update a journal project registry."""
        existing = await self.get_project_by_title(title)
        now = datetime.now(timezone.utc)
        if existing:
            existing.description = description
            existing.principal_investigator = principal_investigator
            existing.status = status
            existing.updated_at = now
            await self.session.flush()
            return existing

        project = JournalProject(
            title=title,
            description=description,
            principal_investigator=principal_investigator,
            status=status
        )
        self.session.add(project)
        await self.session.flush()
        return project

    async def save_manuscript(
        self,
        project_id: UUID,
        title: str,
        abstract: str,
        keywords: List[str],
        sections: dict,
        latex_content: Optional[str] = None,
        pdf_path: Optional[str] = None
    ) -> JournalManuscript:
        """Create or update a journal manuscript bound to a project."""
        query = select(JournalManuscript).filter(JournalManuscript.project_id == project_id)
        result = await self.session.execute(query)
        m = result.scalars().first()

        now = datetime.now(timezone.utc)
        if m:
            m.title = title
            m.abstract = abstract
            m.keywords = keywords
            m.extended_introduction = sections.get("extended_introduction", "")
            m.comprehensive_related_work = sections.get("comprehensive_related_work", "")
            m.research_gap_analysis = sections.get("research_gap_analysis", "")
            m.clinical_background = sections.get("clinical_background", "")
            m.mathematical_formulation = sections.get("mathematical_formulation", "")
            m.system_architecture = sections.get("system_architecture", "")
            m.algorithmic_details = sections.get("algorithmic_details", "")
            m.experimental_design = sections.get("experimental_design", "")
            m.statistical_validation = sections.get("statistical_validation", "")
            m.threats_to_validity = sections.get("threats_to_validity", "")
            m.ethical_considerations = sections.get("ethical_considerations", "")
            m.clinical_implications = sections.get("clinical_implications", "")
            m.limitations = sections.get("limitations", "")
            m.future_research_directions = sections.get("future_research_directions", "")
            m.conclusion = sections.get("conclusion", "")
            m.latex_content = latex_content
            m.pdf_path = pdf_path
            m.updated_at = now
        else:
            m = JournalManuscript(
                project_id=project_id,
                title=title,
                abstract=abstract,
                keywords=keywords,
                extended_introduction=sections.get("extended_introduction", ""),
                comprehensive_related_work=sections.get("comprehensive_related_work", ""),
                research_gap_analysis=sections.get("research_gap_analysis", ""),
                clinical_background=sections.get("clinical_background", ""),
                mathematical_formulation=sections.get("mathematical_formulation", ""),
                system_architecture=sections.get("system_architecture", ""),
                algorithmic_details=sections.get("algorithmic_details", ""),
                experimental_design=sections.get("experimental_design", ""),
                statistical_validation=sections.get("statistical_validation", ""),
                threats_to_validity=sections.get("threats_to_validity", ""),
                ethical_considerations=sections.get("ethical_considerations", ""),
                clinical_implications=sections.get("clinical_implications", ""),
                limitations=sections.get("limitations", ""),
                future_research_directions=sections.get("future_research_directions", ""),
                conclusion=sections.get("conclusion", ""),
                latex_content=latex_content,
                pdf_path=pdf_path
            )
            self.session.add(m)
        
        await self.session.flush()
        return m

    async def get_manuscript_by_project(self, project_id: UUID) -> Optional[JournalManuscript]:
        """Fetch the journal manuscript of a project."""
        query = select(JournalManuscript).filter(JournalManuscript.project_id == project_id)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_extended_experiment(
        self,
        project_id: UUID,
        name: str,
        experiment_type: str,
        parameters: dict,
        metrics: dict,
        results_summary: str
    ) -> ExtendedExperiment:
        """Create or update an extended experiment."""
        query = (
            select(ExtendedExperiment)
            .filter(ExtendedExperiment.project_id == project_id)
            .filter(ExtendedExperiment.experiment_type == experiment_type)
        )
        result = await self.session.execute(query)
        exp = result.scalars().first()

        now = datetime.now(timezone.utc)
        if exp:
            exp.name = name
            exp.parameters = parameters
            exp.metrics = metrics
            exp.results_summary = results_summary
            exp.updated_at = now
        else:
            exp = ExtendedExperiment(
                project_id=project_id,
                name=name,
                experiment_type=experiment_type,
                parameters=parameters,
                metrics=metrics,
                results_summary=results_summary
            )
            self.session.add(exp)

        await self.session.flush()
        return exp

    async def get_experiments_by_project(self, project_id: UUID) -> List[ExtendedExperiment]:
        """Fetch all experiments for a project."""
        query = select(ExtendedExperiment).filter(ExtendedExperiment.project_id == project_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_literature_paper(
        self,
        project_id: UUID,
        citation_key: str,
        title: str,
        authors: str,
        journal: str,
        year: int,
        search_query: str,
        inclusion_status: str,
        relevance_score: float,
        quality_assessment: dict,
        extraction_data: dict
    ) -> LiteraturePaper:
        """Create or update a literature database paper registry."""
        query = (
            select(LiteraturePaper)
            .filter(LiteraturePaper.project_id == project_id)
            .filter(LiteraturePaper.citation_key == citation_key)
        )
        result = await self.session.execute(query)
        paper = result.scalars().first()

        now = datetime.now(timezone.utc)
        if paper:
            paper.title = title
            paper.authors = authors
            paper.journal = journal
            paper.year = year
            paper.search_query = search_query
            paper.inclusion_status = inclusion_status
            paper.relevance_score = relevance_score
            paper.quality_assessment = quality_assessment
            paper.extraction_data = extraction_data
            paper.updated_at = now
        else:
            paper = LiteraturePaper(
                project_id=project_id,
                citation_key=citation_key,
                title=title,
                authors=authors,
                journal=journal,
                year=year,
                search_query=search_query,
                inclusion_status=inclusion_status,
                relevance_score=relevance_score,
                quality_assessment=quality_assessment,
                extraction_data=extraction_data
            )
            self.session.add(paper)

        await self.session.flush()
        return paper

    async def get_literature_by_project(self, project_id: UUID) -> List[LiteraturePaper]:
        """Fetch all literature papers for a project."""
        query = select(LiteraturePaper).filter(LiteraturePaper.project_id == project_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_supplementary_asset(
        self,
        project_id: UUID,
        name: str,
        asset_type: str,
        file_path: str,
        content_data: str
    ) -> SupplementaryAsset:
        """Create or update a supplementary asset."""
        query = (
            select(SupplementaryAsset)
            .filter(SupplementaryAsset.project_id == project_id)
            .filter(SupplementaryAsset.name == name)
        )
        result = await self.session.execute(query)
        asset = result.scalars().first()

        now = datetime.now(timezone.utc)
        if asset:
            asset.asset_type = asset_type
            asset.file_path = file_path
            asset.content_data = content_data
            asset.updated_at = now
        else:
            asset = SupplementaryAsset(
                project_id=project_id,
                name=name,
                asset_type=asset_type,
                file_path=file_path,
                content_data=content_data
            )
            self.session.add(asset)

        await self.session.flush()
        return asset

    async def get_supplementary_assets_by_project(self, project_id: UUID) -> List[SupplementaryAsset]:
        """Fetch all supplementary assets for a project."""
        query = select(SupplementaryAsset).filter(SupplementaryAsset.project_id == project_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_revision_history(
        self,
        project_id: UUID,
        version: str,
        revision_date: datetime,
        summary_of_changes: str,
        manuscript_snapshot: Optional[str] = None
    ) -> JournalRevisionHistory:
        """Create or update revision history log."""
        query = (
            select(JournalRevisionHistory)
            .filter(JournalRevisionHistory.project_id == project_id)
            .filter(JournalRevisionHistory.version == version)
        )
        result = await self.session.execute(query)
        rev = result.scalars().first()

        now = datetime.now(timezone.utc)
        if rev:
            rev.revision_date = revision_date
            rev.summary_of_changes = summary_of_changes
            rev.manuscript_snapshot = manuscript_snapshot
            rev.updated_at = now
        else:
            rev = JournalRevisionHistory(
                project_id=project_id,
                version=version,
                revision_date=revision_date,
                summary_of_changes=summary_of_changes,
                manuscript_snapshot=manuscript_snapshot
            )
            self.session.add(rev)

        await self.session.flush()
        return rev

    async def get_revisions_by_project(self, project_id: UUID) -> List[JournalRevisionHistory]:
        """Fetch all revisions for a project."""
        query = select(JournalRevisionHistory).filter(JournalRevisionHistory.project_id == project_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_reviewer_response(
        self,
        project_id: UUID,
        reviewer_id: str,
        comment_id: str,
        reviewer_comment: str,
        rebuttal_response: str,
        action_taken: str,
        manuscript_diff: Optional[str] = None
    ) -> ReviewerResponse:
        """Create or update a reviewer response mapping."""
        query = (
            select(ReviewerResponse)
            .filter(ReviewerResponse.project_id == project_id)
            .filter(ReviewerResponse.comment_id == comment_id)
        )
        result = await self.session.execute(query)
        resp = result.scalars().first()

        now = datetime.now(timezone.utc)
        if resp:
            resp.reviewer_id = reviewer_id
            resp.reviewer_comment = reviewer_comment
            resp.rebuttal_response = rebuttal_response
            resp.action_taken = action_taken
            resp.manuscript_diff = manuscript_diff
            resp.updated_at = now
        else:
            resp = ReviewerResponse(
                project_id=project_id,
                reviewer_id=reviewer_id,
                comment_id=comment_id,
                reviewer_comment=reviewer_comment,
                rebuttal_response=rebuttal_response,
                action_taken=action_taken,
                manuscript_diff=manuscript_diff
            )
            self.session.add(resp)

        await self.session.flush()
        return resp

    async def get_reviewer_responses_by_project(self, project_id: UUID) -> List[ReviewerResponse]:
        """Fetch all reviewer responses for a project."""
        query = select(ReviewerResponse).filter(ReviewerResponse.project_id == project_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())
