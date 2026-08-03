from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from uuid import UUID
from datetime import datetime

class DigitalTwinBase(BaseModel):
    patient_id: UUID = Field(..., description="EHR patient UUID reference")
    status: str = Field(default="ACTIVE", description="ACTIVE, DORMANT, DISCONNECTED")

class DigitalTwinCreate(BaseModel):
    patient_id: UUID

class DigitalTwinResponse(DigitalTwinBase):
    id: UUID
    version: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TwinStateResponse(BaseModel):
    id: UUID
    twin_id: UUID
    state_variables: Dict[str, Any]
    physiological_stability: float
    medication_adherence: float
    clinical_confidence: float
    created_at: datetime

    class Config:
        from_attributes = True


class TwinSyncRequest(BaseModel):
    patient_id: UUID


class TwinSyncResponse(BaseModel):
    sync_status: str = Field(..., description="SUCCESS, FAILED, CONFLICT")
    latency_ms: int
    message: str


class TwinSimulationRequest(BaseModel):
    patient_id: UUID
    intervention_type: str = Field(..., description="E.g. MEDICATION_ADHERENCE, DELAYED_FOLLOWUP, DIETARY_CHANGES")
    simulated_improvements: Dict[str, Any] = Field(..., description="Input simulation adjustments (e.g. {'medication_adherence': 1})")


class TwinSimulationResponse(BaseModel):
    twin_id: UUID
    intervention_type: str
    baseline_risk: float
    simulated_risk: float
    risk_reduction: float
    outcome_probability: float
    expected_timeline_days: int = Field(default=30)


class TwinTrajectoryResponse(BaseModel):
    patient_id: UUID
    horizon_days: int
    trajectory: List[Dict[str, Any]] = Field(..., description="List of predicted risk points: [{'day': 1, 'risk_score': 0.74}]")
    confidence_lower: float
    confidence_upper: float


class TwinHistoryResponse(BaseModel):
    patient_id: UUID
    history: List[Dict[str, Any]] = Field(..., description="Chronological record logs of past state variables")


class TwinCompareRequest(BaseModel):
    patient_id_a: UUID
    patient_id_b: UUID


class TwinCompareResponse(BaseModel):
    patient_id_a: UUID
    patient_id_b: UUID
    patient_a_stability: float
    patient_b_stability: float
    jaccard_similarity: float
    clinical_variance: Dict[str, Any]
