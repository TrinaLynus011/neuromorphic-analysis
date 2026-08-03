from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from uuid import UUID
from datetime import datetime

class FederationSessionCreate(BaseModel):
    session_name: str = Field(..., description="Descriptive federation cohort name")

class FederationSessionResponse(BaseModel):
    id: UUID
    session_name: str
    status: str
    round_num: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class HospitalRegistryRequest(BaseModel):
    hospital_name: str = Field(..., description="Unique clinical site identifier")
    api_endpoint: str = Field(..., description="Secure base URL for nodes communication")
    public_key: Optional[str] = Field(None, description="PEM format signature key")

class HospitalNodeResponse(BaseModel):
    id: UUID
    hospital_name: str
    api_endpoint: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class LocalModelUpdatePayload(BaseModel):
    hospital_id: UUID
    local_weights: Dict[str, Any] = Field(..., description="Local weight updates (clipped and noisified)")
    sample_size: int = Field(..., description="Sample count used in local training round")
    local_loss: float = Field(default=0.15)


class FederatedTrainRequest(BaseModel):
    session_id: UUID
    algorithm: str = Field(default="FedAvg", description="FedAvg, FedProx, FedNova, Scaffold")
    updates: List[LocalModelUpdatePayload]


class FederatedTrainResponse(BaseModel):
    session_id: UUID
    round_num: int
    algorithm_used: str
    aggregation_loss: float
    new_version: int


class PrivacyBudgetResponse(BaseModel):
    hospital_id: UUID
    hospital_name: str
    epsilon_limit: float
    delta_limit: float
    spent_epsilon: float
    spent_delta: float
    remaining_epsilon: float

    class Config:
        from_attributes = True
