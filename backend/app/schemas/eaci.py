from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from uuid import UUID
from datetime import datetime

class EaciInferRequest(BaseModel):
    patient_id: UUID = Field(..., description="EHR patient UUID reference")
    event_type: str = Field(..., description="Type of event: E.g. VITALS_HR, LIFESTYLE_DIET, MEDICATION_TAKEN")
    payload: Dict[str, Any] = Field(..., description="Event parameters e.g. {'heart_rate': 108.0}")
    max_latency_ms: Optional[float] = Field(None, description="Upper execution latency threshold constraint")
    max_energy_microjoules: Optional[float] = Field(None, description="Upper energy budget limit constraint")

class EaciInferResponse(BaseModel):
    session_id: UUID
    selected_backend: str = Field(..., description="SNN, TRANSFORMER, LSTM, or CLASSICAL_ML")
    prediction: Dict[str, Any] = Field(..., description="Output classification result")
    confidence: float
    latency_ms: float
    energy_microjoules: float


class SingleEventPayload(BaseModel):
    event_type: str
    payload: Dict[str, Any]

class EaciEventStreamRequest(BaseModel):
    patient_id: UUID
    events: List[SingleEventPayload]

class EaciEventStreamResponse(BaseModel):
    patient_id: UUID
    processed_count: int
    selected_backends: List[str]
    avg_latency_ms: float
    total_energy_microjoules: float


class EaciBackendStatusResponse(BaseModel):
    backend_name: str
    is_available: bool
    avg_latency_ms: float
    avg_energy_microjoules: float
    accuracy_rating: float

    class Config:
        from_attributes = True


class EaciExecutionStatsResponse(BaseModel):
    total_inferences: int
    backend_distribution: Dict[str, int]
    total_energy_microjoules: float
    avg_latency_ms: float
