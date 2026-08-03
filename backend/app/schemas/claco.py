from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from uuid import UUID
from datetime import datetime

class ClacoFeedbackRequest(BaseModel):
    patient_id: UUID = Field(..., description="EHR patient UUID reference")
    feedback_source: str = Field(..., description="E.g. CLINICIAN, DIGITAL_TWIN")
    action: str = Field(..., description="E.g. ACCEPT_RECOMMENDATION, REJECT_RECOMMENDATION")
    details: Dict[str, Any] = Field(..., description="Interaction parameters and values")


class ClacoOutcomeRequest(BaseModel):
    patient_id: UUID
    stabilization_time_days: float
    readmitted: bool
    adherence_rate: float = Field(default=1.0)
    lifestyle_score: float = Field(default=0.8)


class ClacoTrainRequest(BaseModel):
    optimizer_backend: str = Field(..., description="RL, BANDITS, BAYESIAN, or RULE_BASED")
    learning_rate: Optional[float] = Field(0.01)
    epochs: Optional[int] = Field(5)


class ClacoTrainResponse(BaseModel):
    status: str
    previous_version: str
    new_version: str
    loss: float
    reward_improvement: float


class ClacoPolicyStatusResponse(BaseModel):
    policy_id: UUID
    version: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ClacoRewardResponse(BaseModel):
    reward_id: UUID
    patient_id: UUID
    reward_type: str
    value: float
    components: Dict[str, Any]
    created_at: datetime
