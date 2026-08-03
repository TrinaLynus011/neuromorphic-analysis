from uuid import UUID
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.auth_deps import require_permissions
from app.dependencies.db_session import get_db_session
from app.database.models.auth import User
from app.services.clinical_intelligence_service import ClinicalIntelligenceService
from app.services.risk_service import RiskService
from app.ai.registry.model_registry import ModelRegistry
from app.core.logging.logger import logger

router = APIRouter(prefix="/clinical-intelligence", tags=["Clinical Intelligence"])

class TrainRequest(BaseModel):
    experiment_name: str
    architecture_type: str # e.g. logistic_regression, random_forest, xgboost, gradient_boosting
    hyperparameters: Optional[Dict[str, Any]] = None
    version: str = "1.0.0"

class PredictRequest(BaseModel):
    patient_id: UUID
    model_id: Optional[UUID] = None

class BatchPredictRequest(BaseModel):
    patient_ids: List[UUID]
    model_id: Optional[UUID] = None

@router.post("/train", status_code=status.HTTP_201_CREATED)
async def train_model(
    data: TrainRequest,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_permissions(["write_vitals"])) # Admin or clinical researcher
):
    """
    Triggers model training loop, executes cross-validation, 
    calculates performance metrics, registers model, and logs research experiment run.
    """
    try:
        service = ClinicalIntelligenceService(session)
        result = await service.training_engine.execute_training_pipeline(
            experiment_name=data.experiment_name,
            architecture_type=data.architecture_type,
            hyperparameters=data.hyperparameters,
            model_version=data.version
        )
        return result
    except Exception as e:
        logger.error("Failed to run training pipeline", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Model training failed: {str(e)}"
        )

@router.post("/predict", response_model=Dict[str, Any])
async def predict_readmission(
    data: PredictRequest,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_permissions(["read_patient"]))
):
    """Predict hospital readmission risk probability for a single patient."""
    try:
        service = ClinicalIntelligenceService(session)
        return await service.inference_engine.predict_patient_risk(data.patient_id, data.model_id)
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(ve))
    except Exception as e:
        logger.error("Inference run failed", patient_id=str(data.patient_id), error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Inference failed: {str(e)}"
        )

@router.post("/predict/batch", response_model=List[Dict[str, Any]])
async def predict_batch(
    data: BatchPredictRequest,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_permissions(["read_patient"]))
):
    """Predict readmission risk probabilities for a batch of patients."""
    try:
        service = ClinicalIntelligenceService(session)
        return await service.inference_engine.predict_batch_risk(data.patient_ids, data.model_id)
    except Exception as e:
        logger.error("Batch inference run failed", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Batch inference failed: {str(e)}"
        )

@router.get("/models", response_model=List[Dict[str, Any]])
async def list_models(
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_permissions(["read_patient"]))
):
    """Retrieves all registered models in the registry."""
    registry = ModelRegistry(session)
    models = await registry.list_models()
    return [
        {
            "id": str(m.id),
            "name": m.name,
            "version": m.version,
            "architecture_type": m.architecture_type,
            "parameters": m.parameters,
            "is_active": m.is_active,
            "created_at": m.created_at.isoformat() if m.created_at else None
        }
        for m in models
    ]

@router.get("/models/{id}", response_model=Dict[str, Any])
async def get_model_details(
    id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_permissions(["read_patient"]))
):
    """Retrieves detailed metadata for a registered model by UUID."""
    registry = ModelRegistry(session)
    model = await registry.get_model_by_id(id)
    if not model:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Model with ID {id} not found.")
    return {
        "id": str(model.id),
        "name": model.name,
        "version": model.version,
        "architecture_type": model.architecture_type,
        "parameters": model.parameters,
        "is_active": model.is_active,
        "created_at": model.created_at.isoformat() if model.created_at else None
    }

@router.get("/history/{patient_id}", response_model=List[Dict[str, Any]])
async def get_patient_history(
    patient_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_permissions(["read_patient"]))
):
    """Retrieves historical prediction risk scores and snapshots for a patient."""
    risk_service = RiskService(session)
    trajectory = await risk_service.get_patient_trajectory(patient_id)
    results = []
    for t in trajectory:
        snap = await risk_service.risk_repo.get_snapshot(t.id)
        results.append({
            "prediction_id": str(t.id),
            "risk_score": t.risk_score,
            "classification": t.classification,
            "generated_at": t.generated_at.isoformat() if t.generated_at else t.created_at.isoformat(),
            "feature_snapshot": snap.feature_state if snap else {}
        })
    return results

@router.get("/risk/{patient_id}", response_model=Dict[str, Any])
async def get_patient_risk_evolution(
    patient_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_permissions(["read_patient"]))
):
    """Retrieves current risk estimates, trends, slopes, and transitions for a patient."""
    risk_service = RiskService(session)
    try:
        return await risk_service.analyze_risk_trend(patient_id)
    except Exception as e:
        logger.error("Trend analysis failed", patient_id=str(patient_id), error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Risk trend calculation failed: {str(e)}"
        )

@router.get("/risk/timeline/{patient_id}", response_model=Dict[str, Any])
async def get_patient_timeline(
    patient_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_permissions(["read_patient"]))
):
    """Retrieves combined patient clinical events and risk history timeline."""
    risk_service = RiskService(session)
    try:
        return await risk_service.get_risk_timeline(patient_id)
    except Exception as e:
        logger.error("Timeline retrieval failed", patient_id=str(patient_id), error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Timeline retrieval failed: {str(e)}"
        )
