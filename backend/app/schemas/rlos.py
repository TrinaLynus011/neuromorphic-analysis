from pydantic import BaseModel, Field
from uuid import UUID
from typing import Dict, Any, List, Optional
from datetime import datetime

# Knowledge Schemas
class KnowledgeCreateRequest(BaseModel):
    category: str = Field(..., description="RESEARCH_QUESTION, HYPOTHESIS, LESSONS_LEARNED, FUTURE_IDEA")
    title: str = Field(..., description="Unique title of the knowledge entry")
    content: str = Field(..., description="Detailed content or justification")
    metadata_json: Optional[Dict[str, Any]] = Field(None, description="Optional metadata tags/authors")

class KnowledgeResponse(BaseModel):
    id: UUID
    category: str
    title: str
    content: str
    metadata_json: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Archive Schemas
class ArchiveResponse(BaseModel):
    id: UUID
    project_name: str
    roadmap: List[Dict[str, Any]]
    contributors: List[Dict[str, Any]]
    timeline: List[Dict[str, Any]]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Notebook Schemas
class NotebookEntryResponse(BaseModel):
    id: UUID
    entry_date: datetime
    title: str
    notes: str
    code_evolution: Optional[str] = None
    performance_improvements: Optional[List[Dict[str, Any]]] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Dataset Schemas
class DatasetRecordResponse(BaseModel):
    id: UUID
    name: str
    version: str
    dataset_type: str
    metadata_json: Dict[str, Any]
    quality_reports: Optional[Dict[str, Any]] = None
    licensing: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Model Schemas
class ModelRecordResponse(BaseModel):
    id: UUID
    name: str
    version: str
    framework: str
    evaluation_reports: Dict[str, Any]
    deployment_status: str
    performance_history: Optional[List[Dict[str, Any]]] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Publication Schemas
class PublicationRecordResponse(BaseModel):
    id: UUID
    title: str
    venue: str
    status: str
    manuscript_url: Optional[str] = None
    reviewer_responses: Optional[List[Dict[str, Any]]] = None
    supplementary_material: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Patent Schemas
class PatentRecordResponse(BaseModel):
    id: UUID
    title: str
    status: str
    claims_tree: Dict[str, Any]
    evidence_package: List[Dict[str, Any]]
    commercialization_assets: Dict[str, Any]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Decision Schemas
class DecisionRecordResponse(BaseModel):
    id: UUID
    title: str
    context: str
    decision: str
    consequences: str
    rejected_alternatives: Optional[List[str]] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Actions Schemas
class RoadmapResponse(BaseModel):
    project_name: str
    roadmap: List[Dict[str, Any]]
    timeline: List[Dict[str, Any]]
    milestones_count: int


class SearchResponse(BaseModel):
    query: str
    knowledge_entries: List[KnowledgeResponse]
    notebook_entries: List[NotebookEntryResponse]
    decisions: List[DecisionRecordResponse]
    datasets: List[DatasetRecordResponse]
    models: List[ModelRecordResponse]
