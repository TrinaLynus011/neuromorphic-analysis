from uuid import UUID
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

class HeartRateSchema(BaseModel):
    value: int = Field(..., ge=0, le=300)
    recorded_at: datetime

    class Config:
        from_attributes = True

class BloodPressureSchema(BaseModel):
    systolic: int = Field(..., ge=0, le=300)
    diastolic: int = Field(..., ge=0, le=200)
    recorded_at: datetime

    class Config:
        from_attributes = True

class TemperatureSchema(BaseModel):
    value: float = Field(..., ge=30.0, le=45.0)
    recorded_at: datetime

    class Config:
        from_attributes = True

class OxygenSaturationSchema(BaseModel):
    value: float = Field(..., ge=0.0, le=100.0)
    recorded_at: datetime

    class Config:
        from_attributes = True

class GlucoseSchema(BaseModel):
    value: float = Field(..., ge=0.0, le=1000.0)
    context: Optional[str] = None
    recorded_at: datetime

    class Config:
        from_attributes = True
