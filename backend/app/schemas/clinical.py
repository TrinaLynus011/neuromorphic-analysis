from uuid import UUID
from datetime import date, datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, EmailStr

class HospitalBase(BaseModel):
    name: str = Field(..., max_length=100)
    address: str = Field(..., max_length=255)

class HospitalCreate(HospitalBase):
    pass

class HospitalResponse(HospitalBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class DepartmentBase(BaseModel):
    hospital_id: UUID
    name: str = Field(..., max_length=100)

class DepartmentCreate(DepartmentBase):
    pass

class DepartmentResponse(DepartmentBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class PatientBase(BaseModel):
    patient_id: str = Field(..., max_length=50, description="Unique clinical hospital identifier")
    name: str = Field(..., max_length=100, description="Patient full name (encrypted in database)")
    age: int = Field(..., ge=0, le=125)
    gender: str = Field(..., max_length=20)
    date_of_birth: date
    primary_physician_id: Optional[UUID] = None

class PatientCreate(PatientBase):
    encrypted_ssn: Optional[str] = None

class PatientResponse(PatientBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class AdmissionBase(BaseModel):
    patient_id: UUID
    hospital_id: UUID
    department_id: UUID
    care_team_id: Optional[UUID] = None
    admit_date: datetime
    reason: str
    status: str = Field(default="active", max_length=50)

class AdmissionCreate(AdmissionBase):
    pass

class AdmissionResponse(AdmissionBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class DischargeBase(BaseModel):
    admission_id: UUID
    discharge_date: datetime
    diagnosis_at_discharge: str
    status: str = Field(default="discharged", max_length=50)

class DischargeCreate(DischargeBase):
    pass

class DischargeResponse(DischargeBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
