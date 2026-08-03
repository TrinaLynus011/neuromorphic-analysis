from uuid import UUID
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update

from app.database.models.prediction import PredictionModel
from app.core.logging.logger import logger

class ModelRegistry:
    """Manages prediction model registration, metadata records, and deployment states in the database."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def register_model(
        self,
        name: str,
        version: str,
        architecture_type: str,
        parameters: dict = None
    ) -> PredictionModel:
        """Creates a new PredictionModel metadata record in the database."""
        # Check if version already exists for this name
        query = select(PredictionModel).filter(
            PredictionModel.name == name,
            PredictionModel.version == version
        )
        result = await self.session.execute(query)
        existing = result.scalars().first()
        if existing:
            logger.info("Model version already registered", name=name, version=version)
            return existing

        model = PredictionModel(
            name=name,
            version=version,
            architecture_type=architecture_type,
            parameters=parameters or {},
            is_active=False
        )
        self.session.add(model)
        await self.session.flush()
        logger.info("Registered new model in registry", id=str(model.id), name=name, version=version)
        return model

    async def get_model_by_id(self, model_id: UUID) -> Optional[PredictionModel]:
        """Fetches a single PredictionModel metadata record by UUID."""
        query = select(PredictionModel).filter(PredictionModel.id == model_id)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def get_active_model(self, architecture_type: Optional[str] = None) -> Optional[PredictionModel]:
        """Fetches the currently active model. Optionally filters by architecture."""
        query = select(PredictionModel).filter(PredictionModel.is_active == True)
        if architecture_type:
            query = query.filter(PredictionModel.architecture_type == architecture_type)
        query = query.order_by(PredictionModel.updated_at.desc()).limit(1)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def list_models(self, limit: int = 100) -> List[PredictionModel]:
        """Lists all registered models in the database."""
        query = select(PredictionModel).order_by(PredictionModel.created_at.desc()).limit(limit)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def set_active_model(self, model_id: UUID) -> Optional[PredictionModel]:
        """Sets the selected model as active and deactivates all other models of the same architecture."""
        target_model = await self.get_model_by_id(model_id)
        if not target_model:
            raise ValueError(f"Model with ID {model_id} not found.")

        # Deactivate other active models
        deactivate_query = (
            update(PredictionModel)
            .where(PredictionModel.id != model_id)
            .values(is_active=False)
        )
        await self.session.execute(deactivate_query)

        # Activate target model
        target_model.is_active = True
        self.session.add(target_model)
        await self.session.flush()
        
        logger.info("Model activated in registry", id=str(model_id), name=target_model.name)
        return target_model
