from typing import Dict, Any
from fastapi import APIRouter, Depends, status
from app.dependencies.auth_deps import require_permissions
from app.services.research_service import ResearchService
from app.database.models.auth import User
from pydantic import BaseModel

router = APIRouter(prefix="/research", tags=["Research Metrics"])

class ExperimentLogSchema(BaseModel):
    name: str
    description: str
    parameters: dict

class ModelRegisterSchema(BaseModel):
    model_name: str
    version: str
    architecture: str

@router.post("/experiments", status_code=status.HTTP_201_CREATED)
async def log_experiment(
    data: ExperimentLogSchema,
    current_user: User = Depends(require_permissions(["read_patient"]))
):
    """Log research experiments and hyperparameter configurations."""
    service = ResearchService()
    return await service.log_experiment(data.name, data.description, data.parameters)

@router.post("/models", response_model=Dict[str, Any])
async def register_model(
    data: ModelRegisterSchema,
    current_user: User = Depends(require_permissions(["read_patient"]))
):
    """Registers SNN or baseline prediction models into the registry."""
    service = ResearchService()
    return await service.register_model(data.model_name, data.version, data.architecture)

@router.get("/reproducibility/{run_id}", response_model=Dict[str, Any])
async def get_reproducibility_metadata(
    run_id: str,
    current_user: User = Depends(require_permissions(["read_patient"]))
):
    """Fetch structured execution configuration history to verify reproducibility."""
    service = ResearchService()
    return await service.fetch_reproducibility_metadata(run_id)
