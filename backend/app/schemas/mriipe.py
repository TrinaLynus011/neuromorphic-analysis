from pydantic import BaseModel, Field
from uuid import UUID
from typing import Dict, Any, List, Optional
from datetime import datetime

# Master Registry Schema
class MasterRegistryResponse(BaseModel):
    id: UUID
    title: str
    description: Optional[str] = None
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Knowledge Graph Schemas
class MriipeNodeResponse(BaseModel):
    id: UUID
    registry_id: UUID
    label: str
    node_type: str
    properties: Optional[Dict[str, Any]] = None

    class Config:
        from_attributes = True


class MriipeEdgeResponse(BaseModel):
    id: UUID
    registry_id: UUID
    source_id: UUID
    target_id: UUID
    relationship_type: str

    class Config:
        from_attributes = True


# Evidence Schema
class MasterEvidenceResponse(BaseModel):
    id: UUID
    registry_id: UUID
    requirement_code: str
    design_decision: str
    experiment_id: str
    benchmark_outcome: Dict[str, Any]
    validation_status: str
    patent_claim_reference: Optional[str] = None

    class Config:
        from_attributes = True


# Publication Schema
class MasterPublicationResponse(BaseModel):
    id: UUID
    registry_id: UUID
    title: str
    venue: str
    status: str
    reviewer_responses: Optional[List[Dict[str, Any]]] = None
    supplementary_material: Optional[Dict[str, Any]] = None

    class Config:
        from_attributes = True


# Patent Schema
class MasterPatentResponse(BaseModel):
    id: UUID
    registry_id: UUID
    title: str
    status: str
    claims_tree: Dict[str, Any]
    evidence_package: List[Dict[str, Any]]
    licensing_assets: Dict[str, Any]

    class Config:
        from_attributes = True


# Commercialization Schema
class MasterCommercializationResponse(BaseModel):
    id: UUID
    registry_id: UUID
    technology_readiness_level: int
    deployment_plans: List[Dict[str, Any]]
    business_models: Dict[str, Any]
    partner_ecosystem: List[Dict[str, Any]]

    class Config:
        from_attributes = True


# Roadmap Schema
class MasterRoadmapResponse(BaseModel):
    id: UUID
    registry_id: UUID
    horizon_1_year: List[Dict[str, Any]]
    horizon_3_year: List[Dict[str, Any]]
    horizon_5_year: List[Dict[str, Any]]
    academic_roadmap: List[Dict[str, Any]]
    industrial_roadmap: List[Dict[str, Any]]

    class Config:
        from_attributes = True


# API Endpoints Schemas
class EcosystemDashboardResponse(BaseModel):
    registry_id: UUID
    title: str
    status: str
    nodes_count: int
    edges_count: int
    latest_evidence: List[MasterEvidenceResponse]
    commercialization_summary: Dict[str, Any]

class EcosystemResearchResponse(BaseModel):
    registry_id: UUID
    themes: List[Dict[str, Any]]
    hypotheses: List[Dict[str, Any]]
    experiments_traceability: List[MasterEvidenceResponse]
    nodes: List[MriipeNodeResponse]

class EcosystemPublicationsResponse(BaseModel):
    registry_id: UUID
    publications: List[MasterPublicationResponse]

class EcosystemPatentsResponse(BaseModel):
    registry_id: UUID
    patents: List[MasterPatentResponse]

class EcosystemCommercializationResponse(BaseModel):
    registry_id: UUID
    commercialization: List[MasterCommercializationResponse]

class EcosystemRoadmapResponse(BaseModel):
    registry_id: UUID
    roadmap: List[MasterRoadmapResponse]

class EcosystemGovernanceResponse(BaseModel):
    registry_id: UUID
    governance_policies: List[Dict[str, Any]]
    ethics_guidelines: List[Dict[str, Any]]
    sustainability_model: Dict[str, Any]
