import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Boolean, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, declared_attr

class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM models."""
    pass

class UUIDMixin:
    """Mixin adding UUID v4 primary key column."""
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True,
        nullable=False,
        comment="Unique identifier for the record"
    )

class TimestampMixin:
    """Mixin adding timezone-aware created_at and updated_at columns."""
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        comment="Time the record was created"
    )
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
        comment="Time the record was last updated"
    )

class SoftDeleteMixin:
    """Mixin adding soft delete properties."""
    is_deleted = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="Flag indicating if the record is soft deleted"
    )
    deleted_at = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="Time the record was soft deleted"
    )

    def soft_delete(self):
        self.is_deleted = True
        self.deleted_at = datetime.now(timezone.utc)

class VersionMixin:
    """Mixin adding version_id column for optimistic concurrency control."""
    version_id = Column(
        Integer,
        default=1,
        nullable=False,
        comment="Optimistic locking version counter"
    )
    
    @declared_attr
    def __mapper_args__(cls):
        return {
            "version_id_col": cls.version_id
        }
