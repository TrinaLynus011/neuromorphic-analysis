from pydantic import BaseModel, Field
from uuid import UUID
from typing import Dict, Any, List, Optional
from datetime import datetime

# Registry Schema
class CommercializationRegistryResponse(BaseModel):
    id: UUID
    title: str
    description: Optional[str] = None
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# TRL Schema
class TRLAssessmentResponse(BaseModel):
    id: UUID
    project_id: UUID
    trl_level: int
    clinical_readiness: str
    operational_readiness: str
    deployment_readiness: str
    scalability_readiness: str
    justification: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Licensing Schema
class LicensingAssetResponse(BaseModel):
    id: UUID
    project_id: UUID
    license_type: str
    pricing_model: str
    price_point: str
    terms: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Partner Schema
class PartnerResponse(BaseModel):
    id: UUID
    project_id: UUID
    name: str
    partner_type: str
    contact_info: Optional[str] = None
    engagement_status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Deployment Schema
class DeploymentPlanResponse(BaseModel):
    id: UUID
    project_id: UUID
    tier: str
    infrastructure: str
    timeline_steps: List[Dict[str, Any]]
    readiness_checklist: Dict[str, Any]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Business Model Schema
class BusinessModelResponse(BaseModel):
    id: UUID
    project_id: UUID
    key_partners: List[str]
    key_activities: List[str]
    key_resources: List[str]
    value_propositions: List[str]
    customer_relationships: List[str]
    channels: List[str]
    customer_segments: List[str]
    cost_structure: List[str]
    revenue_streams: List[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Action/Report Schemas
class CRTTFReportResponse(BaseModel):
    project_id: UUID
    title: str
    technology_readiness_report: Dict[str, Any]
    commercialization_roadmap: Dict[str, Any]
    licensing_strategy: List[LicensingAssetResponse]
    deployment_strategy: List[DeploymentPlanResponse]
    investor_brief: Dict[str, Any]
    technology_transfer_package: Dict[str, Any]
    regulatory_planning: Dict[str, Any]
