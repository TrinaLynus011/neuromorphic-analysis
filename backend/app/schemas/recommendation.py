from uuid import UUID
from datetime import datetime
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

class RecommendationActionSchema(BaseModel):
    id: Optional[UUID] = None
    action_type: str = Field(..., description="E.g. MED_ADJUSTMENT, FOLLOW_UP, HOME_NURSE")
    description: str = Field(..., description="Action detail description")
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    priority_score: Optional[float] = Field(None, ge=0.0, le=100.0)
    urgency: Optional[str] = None
    expected_benefit: Optional[str] = None
    intervention_window_hours: Optional[int] = None

    class Config:
        from_attributes = True

class RecommendationCreate(BaseModel):
    patient_id: UUID
    prediction_id: Optional[UUID] = None
    rule_source: Optional[str] = None
    risk_level_trigger: str
    actions: List[RecommendationActionSchema]

class RecommendationResponse(BaseModel):
    id: UUID
    patient_id: UUID
    prediction_id: Optional[UUID] = None
    rule_source: Optional[str] = None
    risk_level_trigger: str
    status: str
    clinical_notes: Optional[str] = None
    priority_score: Optional[float] = None
    urgency: Optional[str] = None
    severity: Optional[str] = None
    clinical_impact: Optional[str] = None
    confidence: Optional[float] = None
    expected_benefit: Optional[str] = None
    intervention_window_hours: Optional[int] = None
    version: str
    created_at: datetime
    actions: List[RecommendationActionSchema]

    class Config:
        from_attributes = True

class ClinicalRuleBase(BaseModel):
    name: str = Field(..., max_length=100)
    description: str
    rule_type: str = Field(..., description="MEDICATION, VITALS, RISK, LIFESTYLE, LABS")
    version: str = "1.0.0"
    is_active: bool = True
    condition_json: Dict[str, Any]
    proposed_actions: List[Dict[str, Any]]
    guideline_mapping: Optional[str] = None
    evidence_reference: Optional[str] = None

class ClinicalRuleCreate(ClinicalRuleBase):
    pass

class ClinicalRuleResponse(ClinicalRuleBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True

class RecommendationReviewRequest(BaseModel):
    recommendation_id: UUID
    status: str = Field(..., description="approved, rejected, completed")
    clinical_notes: Optional[str] = None
    modified_actions: Optional[List[RecommendationActionSchema]] = None

class RecommendationSimulationRequest(BaseModel):
    patient_id: UUID
    simulated_improvements: Dict[str, Any] = Field(..., description="Simulated clinical features map")

class RecommendationSimulationResponse(BaseModel):
    patient_id: UUID
    original_risk_score: float
    simulated_risk_score: float
    risk_reduction: float
    confidence_score: float
    expected_timeline_days: int

class RecommendationHistoryResponse(BaseModel):
    id: UUID
    patient_id: UUID
    recommendation_id: UUID
    recommendation_version: str
    prediction_version: Optional[str] = None
    explanation_version: Optional[str] = None
    rule_version: Optional[str] = None
    status: str
    clinical_notes: Optional[str] = None
    risk_before: Optional[float] = None
    risk_after: Optional[float] = None
    outcome_status: Optional[str] = None
    outcome_timeline: Optional[Dict[str, Any]] = None
    timestamp: datetime

    class Config:
        from_attributes = True
