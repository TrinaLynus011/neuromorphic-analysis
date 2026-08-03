from pydantic import BaseModel, Field
from uuid import UUID
from typing import Dict, Any, List, Optional
from datetime import datetime

class DatasetGenerateRequest(BaseModel):
    num_patients: int = Field(default=100, ge=10, le=100000)
    disease_prevalence: float = Field(default=0.3, ge=0.0, le=1.0)
    vital_anomaly_rate: float = Field(default=0.15, ge=0.0, le=1.0)
    version_str: str = Field(default="v1.0.0")

class ExperimentRunRequest(BaseModel):
    experiment_name: str
    description: str
    num_patients: int = Field(default=100, ge=10)
    random_seed: int = Field(default=42)

class BenchmarkRequest(BaseModel):
    experiment_id: UUID
    test_size: float = Field(default=0.25, ge=0.05, le=0.95)
    random_seed: int = Field(default=42)

class MetricSummaryResponse(BaseModel):
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    roc_auc: float
    pr_auc: float
    brier_score: float

class EfficiencySummaryResponse(BaseModel):
    training_time_sec: float
    inference_latency_ms: float
    peak_memory_mb: float
    cpu_utilization_pct: float

class BenchmarkResponse(BaseModel):
    id: UUID
    experiment_id: UUID
    architecture_type: str
    metrics: MetricSummaryResponse
    efficiency: EfficiencySummaryResponse

    class Config:
        from_attributes = True

class ExperimentResponse(BaseModel):
    id: UUID
    name: str
    description: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
