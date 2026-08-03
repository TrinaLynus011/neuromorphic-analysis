from typing import Dict, Any, Optional
from pydantic import BaseModel, Field

from uuid import UUID

class PatientBaseSchema(BaseModel):
    patient_id: str = Field(..., max_length=50, description="Unique hospital identifier for the patient")
    name: str = Field(..., max_length=100)
    age: int = Field(..., ge=0, le=125)
    gender: str = Field(..., max_length=20)
    ehr_data: Dict[str, Any] = Field(default_factory=dict, description="Structured clinical history dictionary")

class PatientCreateSchema(PatientBaseSchema):
    pass

class PatientResponseSchema(PatientBaseSchema):
    id: UUID

    class Config:
        from_attributes = True

class RiskPredictionResponseSchema(BaseModel):
    patient_id: str
    risk_score: float = Field(..., description="Readmission risk probability")
    classification: str = Field(..., description="Risk class (LOW/MEDIUM/HIGH/CRITICAL)")
    shapley_values: Dict[str, float] = Field(default_factory=dict, description="Explainable feature attributions")
    modelVersion: str
