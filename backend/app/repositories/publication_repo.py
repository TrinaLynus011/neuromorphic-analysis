from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.base import BaseRepository
from app.database.models.publication import (
    PublicationProject,
    Manuscript,
    PublicationFigure,
    PublicationTable,
    PublicationReference,
    SubmissionHistory,
    ArtifactRegistry
)

class PublicationRepository(BaseRepository[PublicationProject]):
    """
    Repository for all RPAF (Research Publication Automation Framework) database operations.
    """

    def __init__(self, session: AsyncSession):
        super().__init__(model=PublicationProject, session=session)

    async def get_project_by_title(self, title: str) -> Optional[PublicationProject]:
        """Retrieve a publication project by its title."""
        query = select(self.model).filter(self.model.title == title)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_project(
        self,
        title: str,
        principal_investigator: str,
        description: Optional[str] = None,
        status: str = "DRAFT"
    ) -> PublicationProject:
        """Create or update a publication project registry."""
        existing = await self.get_project_by_title(title)
        now = datetime.now(timezone.utc)
        if existing:
            existing.description = description
            existing.principal_investigator = principal_investigator
            existing.status = status
            existing.updated_at = now
            await self.session.flush()
            return existing

        project = PublicationProject(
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
    ) -> Manuscript:
        """Create or update a manuscript bound to a project."""
        query = select(Manuscript).filter(Manuscript.project_id == project_id)
        result = await self.session.execute(query)
        m = result.scalars().first()

        now = datetime.now(timezone.utc)
        if m:
            m.title = title
            m.abstract = abstract
            m.keywords = keywords
            m.introduction = sections.get("introduction", "")
            m.related_work = sections.get("related_work", "")
            m.methodology = sections.get("methodology", "")
            m.system_architecture = sections.get("system_architecture", "")
            m.implementation = sections.get("implementation", "")
            m.experimental_setup = sections.get("experimental_setup", "")
            m.results = sections.get("results", "")
            m.discussion = sections.get("discussion", "")
            m.limitations = sections.get("limitations", "")
            m.future_work = sections.get("future_work", "")
            m.conclusion = sections.get("conclusion", "")
            m.acknowledgements = sections.get("acknowledgements", "")
            m.latex_content = latex_content
            m.pdf_path = pdf_path
            m.updated_at = now
        else:
            m = Manuscript(
                project_id=project_id,
                title=title,
                abstract=abstract,
                keywords=keywords,
                introduction=sections.get("introduction", ""),
                related_work=sections.get("related_work", ""),
                methodology=sections.get("methodology", ""),
                system_architecture=sections.get("system_architecture", ""),
                implementation=sections.get("implementation", ""),
                experimental_setup=sections.get("experimental_setup", ""),
                results=sections.get("results", ""),
                discussion=sections.get("discussion", ""),
                limitations=sections.get("limitations", ""),
                future_work=sections.get("future_work", ""),
                conclusion=sections.get("conclusion", ""),
                acknowledgements=sections.get("acknowledgements", ""),
                latex_content=latex_content,
                pdf_path=pdf_path
            )
            self.session.add(m)
        
        await self.session.flush()
        return m

    async def get_manuscript_by_project(self, project_id: UUID) -> Optional[Manuscript]:
        """Fetch the manuscript of a project."""
        query = select(Manuscript).filter(Manuscript.project_id == project_id)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_figure(
        self,
        project_id: UUID,
        name: str,
        caption: str,
        figure_type: str,
        file_path: str,
        svg_data: str
    ) -> PublicationFigure:
        """Create or update a publication figure."""
        query = (
            select(PublicationFigure)
            .filter(PublicationFigure.project_id == project_id)
            .filter(PublicationFigure.figure_type == figure_type)
        )
        result = await self.session.execute(query)
        fig = result.scalars().first()

        now = datetime.now(timezone.utc)
        if fig:
            fig.name = name
            fig.caption = caption
            fig.file_path = file_path
            fig.svg_data = svg_data
            fig.updated_at = now
        else:
            fig = PublicationFigure(
                project_id=project_id,
                name=name,
                caption=caption,
                figure_type=figure_type,
                file_path=file_path,
                svg_data=svg_data
            )
            self.session.add(fig)

        await self.session.flush()
        return fig

    async def get_figures_by_project(self, project_id: UUID) -> List[PublicationFigure]:
        """Fetch all figures for a project."""
        query = select(PublicationFigure).filter(PublicationFigure.project_id == project_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_table(
        self,
        project_id: UUID,
        name: str,
        caption: str,
        table_type: str,
        latex_code: str,
        markdown_code: str,
        data_json: dict
    ) -> PublicationTable:
        """Create or update a publication table."""
        query = (
            select(PublicationTable)
            .filter(PublicationTable.project_id == project_id)
            .filter(PublicationTable.table_type == table_type)
        )
        result = await self.session.execute(query)
        tbl = result.scalars().first()

        now = datetime.now(timezone.utc)
        if tbl:
            tbl.name = name
            tbl.caption = caption
            tbl.latex_code = latex_code
            tbl.markdown_code = markdown_code
            tbl.data_json = data_json
            tbl.updated_at = now
        else:
            tbl = PublicationTable(
                project_id=project_id,
                name=name,
                caption=caption,
                table_type=table_type,
                latex_code=latex_code,
                markdown_code=markdown_code,
                data_json=data_json
            )
            self.session.add(tbl)

        await self.session.flush()
        return tbl

    async def get_tables_by_project(self, project_id: UUID) -> List[PublicationTable]:
        """Fetch all tables for a project."""
        query = select(PublicationTable).filter(PublicationTable.project_id == project_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_reference(
        self,
        project_id: UUID,
        citation_key: str,
        title: str,
        authors: str,
        venue: str,
        year: int,
        bibtex: str
    ) -> PublicationReference:
        """Create or update a publication reference."""
        query = (
            select(PublicationReference)
            .filter(PublicationReference.project_id == project_id)
            .filter(PublicationReference.citation_key == citation_key)
        )
        result = await self.session.execute(query)
        ref = result.scalars().first()

        now = datetime.now(timezone.utc)
        if ref:
            ref.title = title
            ref.authors = authors
            ref.venue = venue
            ref.year = year
            ref.bibtex = bibtex
            ref.updated_at = now
        else:
            ref = PublicationReference(
                project_id=project_id,
                citation_key=citation_key,
                title=title,
                authors=authors,
                venue=venue,
                year=year,
                bibtex=bibtex
            )
            self.session.add(ref)

        await self.session.flush()
        return ref

    async def get_references_by_project(self, project_id: UUID) -> List[PublicationReference]:
        """Fetch all references for a project."""
        query = select(PublicationReference).filter(PublicationReference.project_id == project_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_submission_history(
        self,
        project_id: UUID,
        venue: str,
        submission_date: datetime,
        status: str = "PENDING",
        review_comments: Optional[str] = None,
        rebuttal_text: Optional[str] = None
    ) -> SubmissionHistory:
        """Create or update submission history log."""
        sh = SubmissionHistory(
            project_id=project_id,
            venue=venue,
            submission_date=submission_date,
            status=status,
            review_comments=review_comments,
            rebuttal_text=rebuttal_text
        )
        self.session.add(sh)
        await self.session.flush()
        return sh

    async def get_submissions_by_project(self, project_id: UUID) -> List[SubmissionHistory]:
        """Fetch all submission attempts for a project."""
        query = select(SubmissionHistory).filter(SubmissionHistory.project_id == project_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_artifact(
        self,
        project_id: UUID,
        name: str,
        artifact_type: str,
        file_path: str,
        content: str,
        is_verified: bool = False
    ) -> ArtifactRegistry:
        """Create or update a reproducibility artifact record."""
        query = (
            select(ArtifactRegistry)
            .filter(ArtifactRegistry.project_id == project_id)
            .filter(ArtifactRegistry.artifact_type == artifact_type)
        )
        result = await self.session.execute(query)
        art = result.scalars().first()

        now = datetime.now(timezone.utc)
        if art:
            art.name = name
            art.file_path = file_path
            art.content = content
            art.is_verified = is_verified
            art.updated_at = now
        else:
            art = ArtifactRegistry(
                project_id=project_id,
                name=name,
                artifact_type=artifact_type,
                file_path=file_path,
                content=content,
                is_verified=is_verified
            )
            self.session.add(art)

        await self.session.flush()
        return art

    async def get_artifacts_by_project(self, project_id: UUID) -> List[ArtifactRegistry]:
        """Fetch all artifacts for a project."""
        query = select(ArtifactRegistry).filter(ArtifactRegistry.project_id == project_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())
