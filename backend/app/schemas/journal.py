from pydantic import BaseModel, Field
from uuid import UUID
from typing import Dict, Any, List, Optional
from datetime import datetime

# Project Schemas
class JournalProjectBase(BaseModel):
    title: str = Field(..., description="Project title")
    description: Optional[str] = Field(None, description="Detailed project description")
    principal_investigator: str = Field(..., description="Name of Principal Investigator")
    status: str = Field("DRAFT", description="DRAFT, SUBMITTED, REVISION, ACCEPTED, REJECTED")

class JournalProjectCreate(JournalProjectBase):
    pass

class JournalProjectResponse(JournalProjectBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Manuscript Schemas
class JournalManuscriptResponse(BaseModel):
    id: UUID
    project_id: UUID
    title: str
    abstract: str
    keywords: List[str]
    extended_introduction: str
    comprehensive_related_work: str
    research_gap_analysis: str
    clinical_background: str
    mathematical_formulation: str
    system_architecture: str
    algorithmic_details: str
    experimental_design: str
    statistical_validation: str
    threats_to_validity: str
    ethical_considerations: str
    clinical_implications: str
    limitations: str
    future_research_directions: str
    conclusion: str
    latex_content: Optional[str] = None
    pdf_path: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Extended Experiment Schemas
class ExtendedExperimentResponse(BaseModel):
    id: UUID
    project_id: UUID
    name: str
    experiment_type: str
    parameters: Dict[str, Any]
    metrics: Dict[str, Any]
    results_summary: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Literature Paper Schemas
class LiteraturePaperResponse(BaseModel):
    id: UUID
    project_id: UUID
    citation_key: str
    title: str
    authors: str
    journal: str
    year: int
    search_query: Optional[str] = None
    inclusion_status: str
    relevance_score: float
    quality_assessment: Dict[str, Any]
    extraction_data: Dict[str, Any]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Supplementary Asset Schemas
class SupplementaryAssetResponse(BaseModel):
    id: UUID
    project_id: UUID
    name: str
    asset_type: str
    file_path: str
    content_data: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Revision History Schemas
class JournalRevisionHistoryResponse(BaseModel):
    id: UUID
    project_id: UUID
    version: str
    revision_date: datetime
    summary_of_changes: str
    manuscript_snapshot: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Reviewer Response Schemas
class ReviewerResponseResponse(BaseModel):
    id: UUID
    project_id: UUID
    reviewer_id: str
    comment_id: str
    reviewer_comment: str
    rebuttal_response: str
    action_taken: str
    manuscript_diff: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Generate Action Schemas
class JournalGenerateRequest(BaseModel):
    project_id: Optional[UUID] = None
    title: Optional[str] = Field(None, description="Optional custom title for the journal paper")
    authors: Optional[List[str]] = Field(None, description="Optional custom authors list")
    target_journal: Optional[str] = Field("JBI", description="E.g. JBI (Journal of Biomedical Informatics), JAMIA, Lancet Digital Health")

class JournalGenerateResponse(BaseModel):
    project_id: UUID
    manuscript_id: UUID
    status: str
    message: str
    details: Dict[str, Any]


# Clinical Validation Schemas
class ClinicalValidationResponse(BaseModel):
    project_id: UUID
    workflow_integration: str
    decision_support_integration: str
    expected_clinical_benefits: List[str]
    deployment_considerations: List[str]
    risk_assessment: List[Dict[str, Any]]
    safety_considerations: List[str]


# Checklist Schemas
class ChecklistResponse(BaseModel):
    project_id: UUID
    formatting_ok: bool
    reference_integrity_ok: bool
    validation_ok: bool
    artifacts_ok: bool
    issues: List[str]
