from pydantic import BaseModel, Field
from uuid import UUID
from typing import Dict, Any, List, Optional
from datetime import datetime

# Portfolio Schemas
class PatentPortfolioBase(BaseModel):
    title: str = Field(..., description="Patent portfolio title")
    description: Optional[str] = Field(None, description="Detailed portfolio description")
    status: str = Field("IDENTIFIED", description="IDENTIFIED, DRAFTED, FILED, GRANTED")
    inventors: List[str] = Field(..., description="Inventor list")
    filing_strategy: Optional[str] = Field("PCT", description="E.g. PCT, USPTO, EPO")

class PatentPortfolioCreate(PatentPortfolioBase):
    pass

class PatentPortfolioResponse(PatentPortfolioBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Innovation Schemas
class InnovationRegistryResponse(BaseModel):
    id: UUID
    portfolio_id: UUID
    name: str
    innovation_type: str
    technical_description: str
    novelty_justification: str
    performance_gain: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Claim Schemas
class ClaimRepositoryResponse(BaseModel):
    id: UUID
    portfolio_id: UUID
    claim_number: int
    claim_type: str
    claim_text: str
    parent_claim_number: Optional[int] = None
    feature_mapping: List[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Prior Art Schemas
class PriorArtRepositoryResponse(BaseModel):
    id: UUID
    portfolio_id: UUID
    citation_reference: str
    title: str
    similarity_level: str
    differentiation: str
    inventive_step_notes: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Evidence Schemas
class PatentEvidenceResponse(BaseModel):
    id: UUID
    portfolio_id: UUID
    claim_reference: str
    evidence_type: str
    reference_id: str
    summary_data: Dict[str, Any]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Commercialization Schemas
class CommercializationAssetResponse(BaseModel):
    id: UUID
    portfolio_id: UUID
    technology_readiness_level: int
    licensing_opportunities: List[str]
    value_proposition: str
    competitive_positioning: str
    commercial_advantages: List[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Actions Schemas
class PatentAnalyzeRequest(BaseModel):
    portfolio_id: Optional[UUID] = None
    title: Optional[str] = Field(None, description="Optional custom title for the patent portfolio")
    inventors: Optional[List[str]] = Field(None, description="Optional custom list of inventors")
    filing_strategy: Optional[str] = Field("PCT", description="PCT, USPTO, EPO")

class PatentAnalyzeResponse(BaseModel):
    portfolio_id: UUID
    status: str
    message: str
    details: Dict[str, Any]


class PatentFamilyResponse(BaseModel):
    portfolio_id: UUID
    families: List[Dict[str, Any]]
    continuation_opportunities: List[str]


class PatentClaimsResponse(BaseModel):
    portfolio_id: UUID
    independent_claims: List[Dict[str, Any]]
    dependent_claims: List[Dict[str, Any]]
    claim_dependency_tree: Dict[str, Any]
    claim_coverage_matrix: List[Dict[str, Any]]
    innovation_boundaries: List[str]


class PatentInnovationResponse(BaseModel):
    portfolio_id: UUID
    innovations: List[Dict[str, Any]]
    discovered_count: int


class PatentReportResponse(BaseModel):
    portfolio_id: UUID
    title: str
    technical_specification_package: Dict[str, Any]
    innovation_report: Dict[str, Any]
    novelty_report: Dict[str, Any]
    inventive_step_report: Dict[str, Any]
    evidence_package: Dict[str, Any]
    commercialization_summary: Dict[str, Any]
    drawing_specifications: Dict[str, Any]
