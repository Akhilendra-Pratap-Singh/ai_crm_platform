import uuid
from typing import Generic, TypeVar

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.base import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """Shared CRUD primitives for a single SQLAlchemy model.

    Subclasses set `model` to the concrete ORM class. All methods operate
    within the caller-supplied `AsyncSession`; commit/rollback boundaries are
    owned by the service layer.
    """

    model: type[ModelType]

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_by_id(self, id_: uuid.UUID) -> ModelType | None:
        return await self.db.get(self.model, id_)

    async def add(self, instance: ModelType) -> ModelType:
        self.db.add(instance)
        await self.db.flush()
        return instance

    async def delete(self, instance: ModelType) -> None:
        await self.db.delete(instance)
        await self.db.flush()
