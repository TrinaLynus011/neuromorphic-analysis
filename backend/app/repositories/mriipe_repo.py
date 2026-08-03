from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.base import BaseRepository
from app.database.models.mriipe import (
    MasterRegistry,
    MriipeNode,
    MriipeEdge,
    MasterEvidenceRegistry,
    MasterPublicationPortfolio,
    MasterPatentPortfolio,
    MasterCommercializationPortfolio,
    MasterInnovationRoadmap
)

class MriipeRepository(BaseRepository[MasterRegistry]):
    """
    Repository for all MRIIPE (Master Research, Innovation & Intellectual Property Ecosystem) database operations.
    """

    def __init__(self, session: AsyncSession):
        super().__init__(model=MasterRegistry, session=session)

    async def get_registry_by_title(self, title: str) -> Optional[MasterRegistry]:
        """Retrieve a master registry by its title."""
        query = select(self.model).filter(self.model.title == title)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_registry(
        self,
        title: str,
        description: Optional[str] = None,
        status: str = "ACTIVE"
    ) -> MasterRegistry:
        """Create or update a master registry."""
        existing = await self.get_registry_by_title(title)
        now = datetime.now(timezone.utc)
        if existing:
            existing.description = description
            existing.status = status
            existing.updated_at = now
            await self.session.flush()
            return existing

        registry = MasterRegistry(
            title=title,
            description=description,
            status=status
        )
        self.session.add(registry)
        await self.session.flush()
        return registry

    # Node Operations
    async def save_node(
        self,
        registry_id: UUID,
        label: str,
        node_type: str,
        properties: Optional[dict] = None
    ) -> MriipeNode:
        """Create or update a knowledge graph node."""
        query = (
            select(MriipeNode)
            .filter(MriipeNode.registry_id == registry_id)
            .filter(MriipeNode.label == label)
        )
        result = await self.session.execute(query)
        existing = result.scalars().first()

        now = datetime.now(timezone.utc)
        if existing:
            existing.node_type = node_type
            existing.properties = properties or {}
            existing.updated_at = now
        else:
            existing = MriipeNode(
                registry_id=registry_id,
                label=label,
                node_type=node_type,
                properties=properties or {}
            )
            self.session.add(existing)

        await self.session.flush()
        return existing

    async def get_nodes_by_registry(self, registry_id: UUID) -> List[MriipeNode]:
        """Fetch all nodes for a registry."""
        query = select(MriipeNode).filter(MriipeNode.registry_id == registry_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    # Edge Operations
    async def save_edge(
        self,
        registry_id: UUID,
        source_id: UUID,
        target_id: UUID,
        relationship_type: str
    ) -> MriipeEdge:
        """Create or update a knowledge graph edge."""
        query = (
            select(MriipeEdge)
            .filter(MriipeEdge.registry_id == registry_id)
            .filter(MriipeEdge.source_id == source_id)
            .filter(MriipeEdge.target_id == target_id)
        )
        result = await self.session.execute(query)
        existing = result.scalars().first()

        now = datetime.now(timezone.utc)
        if existing:
            existing.relationship_type = relationship_type
            existing.updated_at = now
        else:
            existing = MriipeEdge(
                registry_id=registry_id,
                source_id=source_id,
                target_id=target_id,
                relationship_type=relationship_type
            )
            self.session.add(existing)

        await self.session.flush()
        return existing

    async def get_edges_by_registry(self, registry_id: UUID) -> List[MriipeEdge]:
        """Fetch all edges for a registry."""
        query = select(MriipeEdge).filter(MriipeEdge.registry_id == registry_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    # Evidence Operations
    async def save_evidence_registry(
        self,
        registry_id: UUID,
        requirement_code: str,
        design_decision: str,
        experiment_id: str,
        benchmark_outcome: dict,
        validation_status: str,
        patent_claim_reference: Optional[str] = None
    ) -> MasterEvidenceRegistry:
        """Create or update a master evidence record."""
        query = (
            select(MasterEvidenceRegistry)
            .filter(MasterEvidenceRegistry.registry_id == registry_id)
            .filter(MasterEvidenceRegistry.requirement_code == requirement_code)
        )
        result = await self.session.execute(query)
        existing = result.scalars().first()

        now = datetime.now(timezone.utc)
        if existing:
            existing.design_decision = design_decision
            existing.experiment_id = experiment_id
            existing.benchmark_outcome = benchmark_outcome
            existing.validation_status = validation_status
            existing.patent_claim_reference = patent_claim_reference
            existing.updated_at = now
        else:
            existing = MasterEvidenceRegistry(
                registry_id=registry_id,
                requirement_code=requirement_code,
                design_decision=design_decision,
                experiment_id=experiment_id,
                benchmark_outcome=benchmark_outcome,
                validation_status=validation_status,
                patent_claim_reference=patent_claim_reference
            )
            self.session.add(existing)

        await self.session.flush()
        return existing

    async def get_evidence_by_registry(self, registry_id: UUID) -> List[MasterEvidenceRegistry]:
        """Fetch all evidence mapping trails for a registry."""
        query = select(MasterEvidenceRegistry).filter(MasterEvidenceRegistry.registry_id == registry_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    # Publication Operations
    async def save_publication(
        self,
        registry_id: UUID,
        title: str,
        venue: str,
        status: str = "ARCHIVED",
        reviewer_responses: Optional[List[dict]] = None,
        supplementary_material: Optional[dict] = None
    ) -> MasterPublicationPortfolio:
        """Create or update a publication reference."""
        query = select(MasterPublicationPortfolio).filter(MasterPublicationPortfolio.title == title)
        result = await self.session.execute(query)
        existing = result.scalars().first()

        now = datetime.now(timezone.utc)
        if existing:
            existing.venue = venue
            existing.status = status
            existing.reviewer_responses = reviewer_responses or []
            existing.supplementary_material = supplementary_material or {}
            existing.updated_at = now
        else:
            existing = MasterPublicationPortfolio(
                registry_id=registry_id,
                title=title,
                venue=venue,
                status=status,
                reviewer_responses=reviewer_responses or [],
                supplementary_material=supplementary_material or {}
            )
            self.session.add(existing)

        await self.session.flush()
        return existing

    async def get_publications_by_registry(self, registry_id: UUID) -> List[MasterPublicationPortfolio]:
        """Fetch all publications for a registry."""
        query = select(MasterPublicationPortfolio).filter(MasterPublicationPortfolio.registry_id == registry_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    # Patent Operations
    async def save_patent(
        self,
        registry_id: UUID,
        title: str,
        status: str = "ARCHIVED",
        claims_tree: Optional[dict] = None,
        evidence_package: Optional[List[dict]] = None,
        licensing_assets: Optional[dict] = None
    ) -> MasterPatentPortfolio:
        """Create or update a patent application."""
        query = select(MasterPatentPortfolio).filter(MasterPatentPortfolio.title == title)
        result = await self.session.execute(query)
        existing = result.scalars().first()

        now = datetime.now(timezone.utc)
        if existing:
            existing.status = status
            existing.claims_tree = claims_tree or {}
            existing.evidence_package = evidence_package or []
            existing.licensing_assets = licensing_assets or {}
            existing.updated_at = now
        else:
            existing = MasterPatentPortfolio(
                registry_id=registry_id,
                title=title,
                status=status,
                claims_tree=claims_tree or {},
                evidence_package=evidence_package or [],
                licensing_assets=licensing_assets or {}
            )
            self.session.add(existing)

        await self.session.flush()
        return existing

    async def get_patents_by_registry(self, registry_id: UUID) -> List[MasterPatentPortfolio]:
        """Fetch all patent records for a registry."""
        query = select(MasterPatentPortfolio).filter(MasterPatentPortfolio.registry_id == registry_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    # Commercialization Operations
    async def save_commercialization(
        self,
        registry_id: UUID,
        technology_readiness_level: int,
        deployment_plans: List[dict],
        business_models: dict,
        partner_ecosystem: List[dict]
    ) -> MasterCommercializationPortfolio:
        """Create or update a commercialization record."""
        query = select(MasterCommercializationPortfolio).filter(MasterCommercializationPortfolio.registry_id == registry_id)
        result = await self.session.execute(query)
        existing = result.scalars().first()

        now = datetime.now(timezone.utc)
        if existing:
            existing.technology_readiness_level = technology_readiness_level
            existing.deployment_plans = deployment_plans
            existing.business_models = business_models
            existing.partner_ecosystem = partner_ecosystem
            existing.updated_at = now
        else:
            existing = MasterCommercializationPortfolio(
                registry_id=registry_id,
                technology_readiness_level=technology_readiness_level,
                deployment_plans=deployment_plans,
                business_models=business_models,
                partner_ecosystem=partner_ecosystem
            )
            self.session.add(existing)

        await self.session.flush()
        return existing

    async def get_commercializations_by_registry(self, registry_id: UUID) -> List[MasterCommercializationPortfolio]:
        """Fetch commercialization listings for a registry."""
        query = select(MasterCommercializationPortfolio).filter(MasterCommercializationPortfolio.registry_id == registry_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    # Roadmap Operations
    async def save_roadmap(
        self,
        registry_id: UUID,
        horizon_1_year: List[dict],
        horizon_3_year: List[dict],
        horizon_5_year: List[dict],
        academic_roadmap: List[dict],
        industrial_roadmap: List[dict]
    ) -> MasterInnovationRoadmap:
        """Create or update a roadmap timeline."""
        query = select(MasterInnovationRoadmap).filter(MasterInnovationRoadmap.registry_id == registry_id)
        result = await self.session.execute(query)
        existing = result.scalars().first()

        now = datetime.now(timezone.utc)
        if existing:
            existing.horizon_1_year = horizon_1_year
            existing.horizon_3_year = horizon_3_year
            existing.horizon_5_year = horizon_5_year
            existing.academic_roadmap = academic_roadmap
            existing.industrial_roadmap = industrial_roadmap
            existing.updated_at = now
        else:
            existing = MasterInnovationRoadmap(
                registry_id=registry_id,
                horizon_1_year=horizon_1_year,
                horizon_3_year=horizon_3_year,
                horizon_5_year=horizon_5_year,
                academic_roadmap=academic_roadmap,
                industrial_roadmap=industrial_roadmap
            )
            self.session.add(existing)

        await self.session.flush()
        return existing

    async def get_roadmaps_by_registry(self, registry_id: UUID) -> List[MasterInnovationRoadmap]:
        """Fetch roadmap records for a registry."""
        query = select(MasterInnovationRoadmap).filter(MasterInnovationRoadmap.registry_id == registry_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())
