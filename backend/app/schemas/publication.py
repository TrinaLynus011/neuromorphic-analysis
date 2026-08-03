from pydantic import BaseModel, Field
from uuid import UUID
from typing import Dict, Any, List, Optional
from datetime import datetime

# Project Schemas
class PublicationProjectBase(BaseModel):
    title: str = Field(..., description="Project title")
    description: Optional[str] = Field(None, description="Detailed project description")
    principal_investigator: str = Field(..., description="Name of Principal Investigator")
    status: str = Field("DRAFT", description="DRAFT, COMPLETED, SUBMITTED")

class PublicationProjectCreate(PublicationProjectBase):
    pass

class PublicationProjectResponse(PublicationProjectBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Manuscript Schemas
class ManuscriptResponse(BaseModel):
    id: UUID
    project_id: UUID
    title: str
    abstract: str
    keywords: List[str]
    introduction: str
    related_work: str
    methodology: str
    system_architecture: str
    implementation: str
    experimental_setup: str
    results: str
    discussion: str
    limitations: str
    future_work: str
    conclusion: str
    acknowledgements: str
    latex_content: Optional[str] = None
    pdf_path: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Figure Schemas
class PublicationFigureResponse(BaseModel):
    id: UUID
    project_id: UUID
    name: str
    caption: str
    figure_type: str
    file_path: str
    svg_data: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Table Schemas
class PublicationTableResponse(BaseModel):
    id: UUID
    project_id: UUID
    name: str
    caption: str
    table_type: str
    latex_code: str
    markdown_code: str
    data_json: Dict[str, Any]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Reference Schemas
class PublicationReferenceResponse(BaseModel):
    id: UUID
    project_id: UUID
    citation_key: str
    title: str
    authors: str
    venue: str
    year: int
    bibtex: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Submission History Schemas
class SubmissionHistoryBase(BaseModel):
    venue: str
    submission_date: datetime
    status: str = "PENDING"
    review_comments: Optional[str] = None
    rebuttal_text: Optional[str] = None

class SubmissionHistoryCreate(SubmissionHistoryBase):
    pass

class SubmissionHistoryResponse(SubmissionHistoryBase):
    id: UUID
    project_id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Artifact Registry Schemas
class ArtifactRegistryResponse(BaseModel):
    id: UUID
    project_id: UUID
    name: str
    artifact_type: str
    file_path: str
    content: str
    is_verified: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Action Schemas
class PublicationGenerateRequest(BaseModel):
    project_id: Optional[UUID] = None
    title: Optional[str] = Field(None, description="Optional custom title for manuscript")
    authors: Optional[List[str]] = Field(None, description="Optional custom authors list")
    venue: Optional[str] = Field("IEEE", description="IEEE, ACM, Springer, Elsevier")

class PublicationGenerateResponse(BaseModel):
    project_id: UUID
    manuscript_id: UUID
    status: str
    message: str
    details: Dict[str, Any]


# Checklist Schemas
class ChecklistResponse(BaseModel):
    project_id: UUID
    formatting_ok: bool
    references_ok: bool
    figures_ok: bool
    tables_ok: bool
    captions_ok: bool
    citation_consistency_ok: bool
    artifact_completeness_ok: bool
    issues: List[str]
