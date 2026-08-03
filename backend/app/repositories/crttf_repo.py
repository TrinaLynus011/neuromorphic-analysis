from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.base import BaseRepository
from app.database.models.crttf import (
    CommercializationRegistry,
    TRLAssessment,
    LicensingAsset,
    PartnerRecord,
    DeploymentPlan,
    BusinessModel
)

class CrttfRepository(BaseRepository[CommercializationRegistry]):
    """
    Repository for all CRTTF (Commercialization, Regulatory Strategy & Technology Transfer Framework) database operations.
    """

    def __init__(self, session: AsyncSession):
        super().__init__(model=CommercializationRegistry, session=session)

    async def get_project_by_title(self, title: str) -> Optional[CommercializationRegistry]:
        """Retrieve a commercialization project by its title."""
        query = select(self.model).filter(self.model.title == title)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_project(
        self,
        title: str,
        description: Optional[str] = None,
        status: str = "PLANNING"
    ) -> CommercializationRegistry:
        """Create or update a commercialization project registry."""
        existing = await self.get_project_by_title(title)
        now = datetime.now(timezone.utc)
        if existing:
            existing.description = description
            existing.status = status
            existing.updated_at = now
            await self.session.flush()
            return existing

        project = CommercializationRegistry(
            title=title,
            description=description,
            status=status
        )
        self.session.add(project)
        await self.session.flush()
        return project

    async def save_trl_assessment(
        self,
        project_id: UUID,
        trl_level: int,
        clinical_readiness: str,
        operational_readiness: str,
        deployment_readiness: str,
        scalability_readiness: str,
        justification: str
    ) -> TRLAssessment:
        """Create or update a TRL assessment entry."""
        query = select(TRLAssessment).filter(TRLAssessment.project_id == project_id)
        result = await self.session.execute(query)
        existing = result.scalars().first()

        now = datetime.now(timezone.utc)
        if existing:
            existing.trl_level = trl_level
            existing.clinical_readiness = clinical_readiness
            existing.operational_readiness = operational_readiness
            existing.deployment_readiness = deployment_readiness
            existing.scalability_readiness = scalability_readiness
            existing.justification = justification
            existing.updated_at = now
            await self.session.flush()
            return existing

        assessment = TRLAssessment(
            project_id=project_id,
            trl_level=trl_level,
            clinical_readiness=clinical_readiness,
            operational_readiness=operational_readiness,
            deployment_readiness=deployment_readiness,
            scalability_readiness=scalability_readiness,
            justification=justification
        )
        self.session.add(assessment)
        await self.session.flush()
        return assessment

    async def get_trl_assessments_by_project(self, project_id: UUID) -> List[TRLAssessment]:
        """Fetch all TRL assessments for a project."""
        query = select(TRLAssessment).filter(TRLAssessment.project_id == project_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_licensing_asset(
        self,
        project_id: UUID,
        license_type: str,
        pricing_model: str,
        price_point: str,
        terms: str
    ) -> LicensingAsset:
        """Create or update a licensing asset entry."""
        query = (
            select(LicensingAsset)
            .filter(LicensingAsset.project_id == project_id)
            .filter(LicensingAsset.license_type == license_type)
        )
        result = await self.session.execute(query)
        existing = result.scalars().first()

        now = datetime.now(timezone.utc)
        if existing:
            existing.pricing_model = pricing_model
            existing.price_point = price_point
            existing.terms = terms
            existing.updated_at = now
        else:
            existing = LicensingAsset(
                project_id=project_id,
                license_type=license_type,
                pricing_model=pricing_model,
                price_point=price_point,
                terms=terms
            )
            self.session.add(existing)

        await self.session.flush()
        return existing

    async def get_licensing_assets_by_project(self, project_id: UUID) -> List[LicensingAsset]:
        """Fetch all licensing options for a project."""
        query = select(LicensingAsset).filter(LicensingAsset.project_id == project_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_partner(
        self,
        project_id: UUID,
        name: str,
        partner_type: str,
        contact_info: Optional[str] = None,
        engagement_status: str = "PROPOSED"
    ) -> PartnerRecord:
        """Create or update a partner database record."""
        query = (
            select(PartnerRecord)
            .filter(PartnerRecord.project_id == project_id)
            .filter(PartnerRecord.name == name)
        )
        result = await self.session.execute(query)
        existing = result.scalars().first()

        now = datetime.now(timezone.utc)
        if existing:
            existing.partner_type = partner_type
            existing.contact_info = contact_info
            existing.engagement_status = engagement_status
            existing.updated_at = now
        else:
            existing = PartnerRecord(
                project_id=project_id,
                name=name,
                partner_type=partner_type,
                contact_info=contact_info,
                engagement_status=engagement_status
            )
            self.session.add(existing)

        await self.session.flush()
        return existing

    async def get_partners_by_project(self, project_id: UUID) -> List[PartnerRecord]:
        """Fetch all partners for a project."""
        query = select(PartnerRecord).filter(PartnerRecord.project_id == project_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_deployment_plan(
        self,
        project_id: UUID,
        tier: str,
        infrastructure: str,
        timeline_steps: List[dict],
        readiness_checklist: dict
    ) -> DeploymentPlan:
        """Create or update a deployment rollout plan."""
        query = (
            select(DeploymentPlan)
            .filter(DeploymentPlan.project_id == project_id)
            .filter(DeploymentPlan.tier == tier)
        )
        result = await self.session.execute(query)
        existing = result.scalars().first()

        now = datetime.now(timezone.utc)
        if existing:
            existing.infrastructure = infrastructure
            existing.timeline_steps = timeline_steps
            existing.readiness_checklist = readiness_checklist
            existing.updated_at = now
        else:
            existing = DeploymentPlan(
                project_id=project_id,
                tier=tier,
                infrastructure=infrastructure,
                timeline_steps=timeline_steps,
                readiness_checklist=readiness_checklist
            )
            self.session.add(existing)

        await self.session.flush()
        return existing

    async def get_deployment_plans_by_project(self, project_id: UUID) -> List[DeploymentPlan]:
        """Fetch all deployment plans for a project."""
        query = select(DeploymentPlan).filter(DeploymentPlan.project_id == project_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_business_model(
        self,
        project_id: UUID,
        key_partners: List[str],
        key_activities: List[str],
        key_resources: List[str],
        value_propositions: List[str],
        customer_relationships: List[str],
        channels: List[str],
        customer_segments: List[str],
        cost_structure: List[str],
        revenue_streams: List[str]
    ) -> BusinessModel:
        """Create or update a business model canvas configuration."""
        query = select(BusinessModel).filter(BusinessModel.project_id == project_id)
        result = await self.session.execute(query)
        existing = result.scalars().first()

        now = datetime.now(timezone.utc)
        if existing:
            existing.key_partners = key_partners
            existing.key_activities = key_activities
            existing.key_resources = key_resources
            existing.value_propositions = value_propositions
            existing.customer_relationships = customer_relationships
            existing.channels = channels
            existing.customer_segments = customer_segments
            existing.cost_structure = cost_structure
            existing.revenue_streams = revenue_streams
            existing.updated_at = now
            await self.session.flush()
            return existing

        model = BusinessModel(
            project_id=project_id,
            key_partners=key_partners,
            key_activities=key_activities,
            key_resources=key_resources,
            value_propositions=value_propositions,
            customer_relationships=customer_relationships,
            channels=channels,
            customer_segments=customer_segments,
            cost_structure=cost_structure,
            revenue_streams=revenue_streams
        )
        self.session.add(model)
        await self.session.flush()
        return model

    async def get_business_model_by_project(self, project_id: UUID) -> Optional[BusinessModel]:
        """Fetch the business model for a project."""
        query = select(BusinessModel).filter(BusinessModel.project_id == project_id)
        result = await self.session.execute(query)
        return result.scalars().first()
