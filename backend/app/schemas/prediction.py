from uuid import UUID
from datetime import datetime
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

class PredictionModelBase(BaseModel):
    name: str = Field(..., max_length=100)
    version: str = Field(..., max_length=50)
    architecture_type: str = Field(..., max_length=50)
    parameters: Optional[Dict[str, Any]] = None
    is_active: bool = False

class PredictionModelResponse(PredictionModelBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True

class RiskPredictionBase(BaseModel):
    patient_id: UUID
    model_id: UUID
    risk_score: float = Field(..., ge=0.0, le=1.0)
    classification: str = Field(..., max_length=50)
    generated_at: datetime

class RiskPredictionResponse(RiskPredictionBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True

class ShapExplanationSchema(BaseModel):
    prediction_id: UUID
    shapley_values: Dict[str, float]
    base_value: float

    class Config:
        from_attributes = True

class RecommendationBase(BaseModel):
    patient_id: UUID
    prediction_id: Optional[UUID] = None
    rule_source: Optional[str] = None
    risk_level_trigger: str
    created_at: datetime

class RecommendationResponse(RecommendationBase):
    id: UUID

    class Config:
        from_attributes = True
