from uuid import UUID
from typing import Generic, TypeVar, Type, Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

ModelType = TypeVar("ModelType")

class BaseRepository(Generic[ModelType]):
    """Generic repository base class implementing common CRUD operations."""
    
    def __init__(self, model: Type[ModelType], session: AsyncSession):
        self.model = model
        self.session = session

    async def get_by_id(self, id: UUID) -> Optional[ModelType]:
        """Retrieve a record by its UUID identifier."""
        result = await self.session.execute(
            select(self.model).filter(self.model.id == id)
        )
        return result.scalars().first()

    async def list_all(self, limit: int = 100, offset: int = 0) -> List[ModelType]:
        """Retrieve multiple records with limits and offsets."""
        query = select(self.model)
        # Handle soft delete filtering dynamically if supported by model
        if hasattr(self.model, "is_deleted"):
            query = query.filter(self.model.is_deleted == False)
            
        result = await self.session.execute(
            query.limit(limit).offset(offset)
        )
        return list(result.scalars().all())

    async def save(self, obj: ModelType) -> ModelType:
        """Persist or update an object in PostgreSQL database."""
        self.session.add(obj)
        await self.session.flush()
        return obj

    async def delete(self, obj: ModelType, soft: bool = True) -> None:
        """Delete an object, dynamically executing soft or hard delete."""
        if soft and hasattr(obj, "soft_delete"):
            obj.soft_delete()
            self.session.add(obj)
        else:
            await self.session.delete(obj)
        await self.session.flush()
