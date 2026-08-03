from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.base import BaseRepository
from app.database.models.rlos import (
    KnowledgeEntry,
    ResearchArchive,
    NotebookEntry,
    DatasetRecord,
    ModelRecord,
    PublicationRecord,
    PatentRecord,
    DecisionRecord
)

class RlosRepository(BaseRepository[KnowledgeEntry]):
    """
    Repository for all RLOS (Research Laboratory Operating System) database operations.
    """

    def __init__(self, session: AsyncSession):
        super().__init__(model=KnowledgeEntry, session=session)

    # Knowledge Operations
    async def get_knowledge_by_title(self, title: str) -> Optional[KnowledgeEntry]:
        query = select(KnowledgeEntry).filter(KnowledgeEntry.title == title)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_knowledge(
        self,
        category: str,
        title: str,
        content: str,
        metadata_json: Optional[dict] = None
    ) -> KnowledgeEntry:
        existing = await self.get_knowledge_by_title(title)
        now = datetime.now(timezone.utc)
        if existing:
            existing.category = category
            existing.content = content
            existing.metadata_json = metadata_json or {}
            existing.updated_at = now
            await self.session.flush()
            return existing

        entry = KnowledgeEntry(
            category=category,
            title=title,
            content=content,
            metadata_json=metadata_json or {}
        )
        self.session.add(entry)
        await self.session.flush()
        return entry

    # Archive Operations
    async def get_archive_by_project(self, project_name: str) -> Optional[ResearchArchive]:
        query = select(ResearchArchive).filter(ResearchArchive.project_name == project_name)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_archive(
        self,
        project_name: str,
        roadmap: List[dict],
        contributors: List[dict],
        timeline: List[dict]
    ) -> ResearchArchive:
        existing = await self.get_archive_by_project(project_name)
        now = datetime.now(timezone.utc)
        if existing:
            existing.roadmap = roadmap
            existing.contributors = contributors
            existing.timeline = timeline
            existing.updated_at = now
            await self.session.flush()
            return existing

        archive = ResearchArchive(
            project_name=project_name,
            roadmap=roadmap,
            contributors=contributors,
            timeline=timeline
        )
        self.session.add(archive)
        await self.session.flush()
        return archive

    # Notebook Operations
    async def save_notebook_entry(
        self,
        entry_date: datetime,
        title: str,
        notes: str,
        code_evolution: Optional[str] = None,
        performance_improvements: Optional[List[dict]] = None
    ) -> NotebookEntry:
        query = select(NotebookEntry).filter(NotebookEntry.title == title)
        result = await self.session.execute(query)
        existing = result.scalars().first()

        now = datetime.now(timezone.utc)
        if existing:
            existing.notes = notes
            existing.code_evolution = code_evolution
            existing.performance_improvements = performance_improvements
            existing.updated_at = now
            await self.session.flush()
            return existing

        entry = NotebookEntry(
            entry_date=entry_date,
            title=title,
            notes=notes,
            code_evolution=code_evolution,
            performance_improvements=performance_improvements
        )
        self.session.add(entry)
        await self.session.flush()
        return entry

    async def get_notebook_entries(self, limit: int = 50) -> List[NotebookEntry]:
        query = select(NotebookEntry).order_by(NotebookEntry.entry_date.desc()).limit(limit)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    # Dataset Operations
    async def get_dataset_by_name(self, name: str) -> Optional[DatasetRecord]:
        query = select(DatasetRecord).filter(DatasetRecord.name == name)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_dataset(
        self,
        name: str,
        version: str,
        dataset_type: str,
        metadata_json: dict,
        quality_reports: Optional[dict] = None,
        licensing: str = "MIT"
    ) -> DatasetRecord:
        existing = await self.get_dataset_by_name(name)
        now = datetime.now(timezone.utc)
        if existing:
            existing.version = version
            existing.dataset_type = dataset_type
            existing.metadata_json = metadata_json
            existing.quality_reports = quality_reports
            existing.licensing = licensing
            existing.updated_at = now
            await self.session.flush()
            return existing

        dataset = DatasetRecord(
            name=name,
            version=version,
            dataset_type=dataset_type,
            metadata_json=metadata_json,
            quality_reports=quality_reports,
            licensing=licensing
        )
        self.session.add(dataset)
        await self.session.flush()
        return dataset

    async def get_all_datasets(self) -> List[DatasetRecord]:
        query = select(DatasetRecord)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    # Model Operations
    async def get_model_by_name(self, name: str) -> Optional[ModelRecord]:
        query = select(ModelRecord).filter(ModelRecord.name == name)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_model(
        self,
        name: str,
        version: str,
        framework: str,
        evaluation_reports: dict,
        deployment_status: str = "OFFLINE",
        performance_history: Optional[List[dict]] = None
    ) -> ModelRecord:
        existing = await self.get_model_by_name(name)
        now = datetime.now(timezone.utc)
        if existing:
            existing.version = version
            existing.framework = framework
            existing.evaluation_reports = evaluation_reports
            existing.deployment_status = deployment_status
            existing.performance_history = performance_history
            existing.updated_at = now
            await self.session.flush()
            return existing

        model_record = ModelRecord(
            name=name,
            version=version,
            framework=framework,
            evaluation_reports=evaluation_reports,
            deployment_status=deployment_status,
            performance_history=performance_history
        )
        self.session.add(model_record)
        await self.session.flush()
        return model_record

    async def get_all_models(self) -> List[ModelRecord]:
        query = select(ModelRecord)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    # Publication Operations
    async def get_publication_by_title(self, title: str) -> Optional[PublicationRecord]:
        query = select(PublicationRecord).filter(PublicationRecord.title == title)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_publication(
        self,
        title: str,
        venue: str,
        status: str = "ARCHIVED",
        manuscript_url: Optional[str] = None,
        reviewer_responses: Optional[List[dict]] = None,
        supplementary_material: Optional[dict] = None
    ) -> PublicationRecord:
        existing = await self.get_publication_by_title(title)
        now = datetime.now(timezone.utc)
        if existing:
            existing.venue = venue
            existing.status = status
            existing.manuscript_url = manuscript_url
            existing.reviewer_responses = reviewer_responses
            existing.supplementary_material = supplementary_material
            existing.updated_at = now
            await self.session.flush()
            return existing

        pub = PublicationRecord(
            title=title,
            venue=venue,
            status=status,
            manuscript_url=manuscript_url,
            reviewer_responses=reviewer_responses,
            supplementary_material=supplementary_material
        )
        self.session.add(pub)
        await self.session.flush()
        return pub

    async def get_all_publications(self) -> List[PublicationRecord]:
        query = select(PublicationRecord)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    # Patent Operations
    async def get_patent_by_title(self, title: str) -> Optional[PatentRecord]:
        query = select(PatentRecord).filter(PatentRecord.title == title)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_patent(
        self,
        title: str,
        status: str = "ARCHIVED",
        claims_tree: Optional[dict] = None,
        evidence_package: Optional[List[dict]] = None,
        commercialization_assets: Optional[dict] = None
    ) -> PatentRecord:
        existing = await self.get_patent_by_title(title)
        now = datetime.now(timezone.utc)
        if existing:
            existing.status = status
            existing.claims_tree = claims_tree or {}
            existing.evidence_package = evidence_package or []
            existing.commercialization_assets = commercialization_assets or {}
            existing.updated_at = now
            await self.session.flush()
            return existing

        pat = PatentRecord(
            title=title,
            status=status,
            claims_tree=claims_tree or {},
            evidence_package=evidence_package or [],
            commercialization_assets=commercialization_assets or {}
        )
        self.session.add(pat)
        await self.session.flush()
        return pat

    async def get_all_patents(self) -> List[PatentRecord]:
        query = select(PatentRecord)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    # Decision Operations
    async def get_decision_by_title(self, title: str) -> Optional[DecisionRecord]:
        query = select(DecisionRecord).filter(DecisionRecord.title == title)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_decision(
        self,
        title: str,
        context: str,
        decision: str,
        consequences: str,
        rejected_alternatives: Optional[List[str]] = None
    ) -> DecisionRecord:
        existing = await self.get_decision_by_title(title)
        now = datetime.now(timezone.utc)
        if existing:
            existing.context = context
            existing.decision = decision
            existing.consequences = consequences
            existing.rejected_alternatives = rejected_alternatives or []
            existing.updated_at = now
            await self.session.flush()
            return existing

        dec = DecisionRecord(
            title=title,
            context=context,
            decision=decision,
            consequences=consequences,
            rejected_alternatives=rejected_alternatives or []
        )
        self.session.add(dec)
        await self.session.flush()
        return dec

    async def get_all_decisions(self) -> List[DecisionRecord]:
        query = select(DecisionRecord)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    # Search Query
    async def search_all(self, query: str) -> dict:
        """Simple case-insensitive text search across knowledge entries, notebooks, decisions, datasets, and models."""
        like_expr = f"%{query}%"
        
        # Knowledge Entries
        k_q = select(KnowledgeEntry).filter(
            or_(
                KnowledgeEntry.title.ilike(like_expr),
                KnowledgeEntry.content.ilike(like_expr)
            )
        )
        k_res = await self.session.execute(k_q)
        knowledge = list(k_res.scalars().all())

        # Notebook Entries
        n_q = select(NotebookEntry).filter(
            or_(
                NotebookEntry.title.ilike(like_expr),
                NotebookEntry.notes.ilike(like_expr)
            )
        )
        n_res = await self.session.execute(n_q)
        notebook = list(n_res.scalars().all())

        # Decisions
        d_q = select(DecisionRecord).filter(
            or_(
                DecisionRecord.title.ilike(like_expr),
                DecisionRecord.context.ilike(like_expr),
                DecisionRecord.decision.ilike(like_expr)
            )
        )
        d_res = await self.session.execute(d_q)
        decisions = list(d_res.scalars().all())

        # Datasets
        ds_q = select(DatasetRecord).filter(DatasetRecord.name.ilike(like_expr))
        ds_res = await self.session.execute(ds_q)
        datasets = list(ds_res.scalars().all())

        # Models
        m_q = select(ModelRecord).filter(ModelRecord.name.ilike(like_expr))
        m_res = await self.session.execute(m_q)
        models = list(m_res.scalars().all())

        return {
            "query": query,
            "knowledge_entries": knowledge,
            "notebook_entries": notebook,
            "decisions": decisions,
            "datasets": datasets,
            "models": models
        }
