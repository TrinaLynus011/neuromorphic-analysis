from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.base import BaseRepository
from app.database.models.patent import (
    PatentPortfolio,
    InnovationRegistry,
    ClaimRepository,
    PriorArtRepository,
    PatentEvidenceRegistry,
    CommercializationAsset
)

class PatentRepository(BaseRepository[PatentPortfolio]):
    """
    Repository for all PEIPF (Patent Engineering & Intellectual Property Portfolio Framework) database operations.
    """

    def __init__(self, session: AsyncSession):
        super().__init__(model=PatentPortfolio, session=session)

    async def get_portfolio_by_title(self, title: str) -> Optional[PatentPortfolio]:
        """Retrieve a patent portfolio registry by its title."""
        query = select(self.model).filter(self.model.title == title)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_portfolio(
        self,
        title: str,
        description: Optional[str] = None,
        status: str = "IDENTIFIED",
        inventors: Optional[List[str]] = None,
        filing_strategy: Optional[str] = "PCT"
    ) -> PatentPortfolio:
        """Create or update a patent portfolio registry."""
        existing = await self.get_portfolio_by_title(title)
        now = datetime.now(timezone.utc)
        invs = inventors or ["Trina Lynus"]
        if existing:
            existing.description = description
            existing.status = status
            existing.inventors = invs
            existing.filing_strategy = filing_strategy
            existing.updated_at = now
            await self.session.flush()
            return existing

        portfolio = PatentPortfolio(
            title=title,
            description=description,
            status=status,
            inventors=invs,
            filing_strategy=filing_strategy
        )
        self.session.add(portfolio)
        await self.session.flush()
        return portfolio

    async def save_innovation(
        self,
        portfolio_id: UUID,
        name: str,
        innovation_type: str,
        technical_description: str,
        novelty_justification: str,
        performance_gain: Optional[str] = None
    ) -> InnovationRegistry:
        """Create or update an innovation registry entry."""
        query = (
            select(InnovationRegistry)
            .filter(InnovationRegistry.portfolio_id == portfolio_id)
            .filter(InnovationRegistry.name == name)
        )
        result = await self.session.execute(query)
        inno = result.scalars().first()

        now = datetime.now(timezone.utc)
        if inno:
            inno.innovation_type = innovation_type
            inno.technical_description = technical_description
            inno.novelty_justification = novelty_justification
            inno.performance_gain = performance_gain
            inno.updated_at = now
        else:
            inno = InnovationRegistry(
                portfolio_id=portfolio_id,
                name=name,
                innovation_type=innovation_type,
                technical_description=technical_description,
                novelty_justification=novelty_justification,
                performance_gain=performance_gain
            )
            self.session.add(inno)

        await self.session.flush()
        return inno

    async def get_innovations_by_portfolio(self, portfolio_id: UUID) -> List[InnovationRegistry]:
        """Fetch all innovations identified for a portfolio."""
        query = select(InnovationRegistry).filter(InnovationRegistry.portfolio_id == portfolio_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_claim(
        self,
        portfolio_id: UUID,
        claim_number: int,
        claim_type: str,
        claim_text: str,
        parent_claim_number: Optional[int] = None,
        feature_mapping: Optional[List[str]] = None
    ) -> ClaimRepository:
        """Create or update a draft claim entry."""
        query = (
            select(ClaimRepository)
            .filter(ClaimRepository.portfolio_id == portfolio_id)
            .filter(ClaimRepository.claim_number == claim_number)
        )
        result = await self.session.execute(query)
        clm = result.scalars().first()

        now = datetime.now(timezone.utc)
        f_map = feature_mapping or []
        if clm:
            clm.claim_type = claim_type
            clm.claim_text = claim_text
            clm.parent_claim_number = parent_claim_number
            clm.feature_mapping = f_map
            clm.updated_at = now
        else:
            clm = ClaimRepository(
                portfolio_id=portfolio_id,
                claim_number=claim_number,
                claim_type=claim_type,
                claim_text=claim_text,
                parent_claim_number=parent_claim_number,
                feature_mapping=f_map
            )
            self.session.add(clm)

        await self.session.flush()
        return clm

    async def get_claims_by_portfolio(self, portfolio_id: UUID) -> List[ClaimRepository]:
        """Fetch all draft claims for a portfolio."""
        query = select(ClaimRepository).filter(ClaimRepository.portfolio_id == portfolio_id).order_by(ClaimRepository.claim_number)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_prior_art(
        self,
        portfolio_id: UUID,
        citation_reference: str,
        title: str,
        similarity_level: str,
        differentiation: str,
        inventive_step_notes: str
    ) -> PriorArtRepository:
        """Create or update a prior art comparison entry."""
        query = (
            select(PriorArtRepository)
            .filter(PriorArtRepository.portfolio_id == portfolio_id)
            .filter(PriorArtRepository.citation_reference == citation_reference)
        )
        result = await self.session.execute(query)
        art = result.scalars().first()

        now = datetime.now(timezone.utc)
        if art:
            art.title = title
            art.similarity_level = similarity_level
            art.differentiation = differentiation
            art.inventive_step_notes = inventive_step_notes
            art.updated_at = now
        else:
            art = PriorArtRepository(
                portfolio_id=portfolio_id,
                citation_reference=citation_reference,
                title=title,
                similarity_level=similarity_level,
                differentiation=differentiation,
                inventive_step_notes=inventive_step_notes
            )
            self.session.add(art)

        await self.session.flush()
        return art

    async def get_prior_art_by_portfolio(self, portfolio_id: UUID) -> List[PriorArtRepository]:
        """Fetch all prior art comparison records for a portfolio."""
        query = select(PriorArtRepository).filter(PriorArtRepository.portfolio_id == portfolio_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_evidence(
        self,
        portfolio_id: UUID,
        claim_reference: str,
        evidence_type: str,
        reference_id: str,
        summary_data: dict
    ) -> PatentEvidenceRegistry:
        """Create or update a patent evidence registry entry."""
        query = (
            select(PatentEvidenceRegistry)
            .filter(PatentEvidenceRegistry.portfolio_id == portfolio_id)
            .filter(PatentEvidenceRegistry.claim_reference == claim_reference)
            .filter(PatentEvidenceRegistry.reference_id == reference_id)
        )
        result = await self.session.execute(query)
        ev = result.scalars().first()

        now = datetime.now(timezone.utc)
        if ev:
            ev.evidence_type = evidence_type
            ev.summary_data = summary_data
            ev.updated_at = now
        else:
            ev = PatentEvidenceRegistry(
                portfolio_id=portfolio_id,
                claim_reference=claim_reference,
                evidence_type=evidence_type,
                reference_id=reference_id,
                summary_data=summary_data
            )
            self.session.add(ev)

        await self.session.flush()
        return ev

    async def get_evidence_by_portfolio(self, portfolio_id: UUID) -> List[PatentEvidenceRegistry]:
        """Fetch all linked evidence records for a portfolio."""
        query = select(PatentEvidenceRegistry).filter(PatentEvidenceRegistry.portfolio_id == portfolio_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_commercialization_asset(
        self,
        portfolio_id: UUID,
        technology_readiness_level: int,
        licensing_opportunities: List[str],
        value_proposition: str,
        competitive_positioning: str,
        commercial_advantages: List[str]
    ) -> CommercializationAsset:
        """Create or update a commercialization asset entry."""
        query = select(CommercializationAsset).filter(CommercializationAsset.portfolio_id == portfolio_id)
        result = await self.session.execute(query)
        asset = result.scalars().first()

        now = datetime.now(timezone.utc)
        if asset:
            asset.technology_readiness_level = technology_readiness_level
            asset.licensing_opportunities = licensing_opportunities
            asset.value_proposition = value_proposition
            asset.competitive_positioning = competitive_positioning
            asset.commercial_advantages = commercial_advantages
            asset.updated_at = now
        else:
            asset = CommercializationAsset(
                portfolio_id=portfolio_id,
                technology_readiness_level=technology_readiness_level,
                licensing_opportunities=licensing_opportunities,
                value_proposition=value_proposition,
                competitive_positioning=competitive_positioning,
                commercial_advantages=commercial_advantages
            )
            self.session.add(asset)

        await self.session.flush()
        return asset

    async def get_commercialization_asset_by_portfolio(self, portfolio_id: UUID) -> Optional[CommercializationAsset]:
        """Fetch the commercialization asset for a portfolio."""
        query = select(CommercializationAsset).filter(CommercializationAsset.portfolio_id == portfolio_id)
        result = await self.session.execute(query)
        return result.scalars().first()
