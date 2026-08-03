from datetime import datetime, timezone
from sqlalchemy import Column, String, ForeignKey, Table, DateTime, Boolean, JSON, Text
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

# Association table for User-Role (Many-to-Many)
user_roles = Table(
    "auth_user_roles",
    Base.metadata,
    Column("user_id", ForeignKey("auth_users.id", ondelete="CASCADE"), primary_key=True),
    Column("role_id", ForeignKey("auth_roles.id", ondelete="CASCADE"), primary_key=True),
)

# Association table for Role-Permission (Many-to-Many)
role_permissions = Table(
    "auth_role_permissions",
    Base.metadata,
    Column("role_id", ForeignKey("auth_roles.id", ondelete="CASCADE"), primary_key=True),
    Column("permission_id", ForeignKey("auth_permissions.id", ondelete="CASCADE"), primary_key=True),
)

class Permission(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "auth_permissions"
    __table_args__ = {"comment": "Permissions for granular Role-Based Access Control"}

    name = Column(String(100), unique=True, index=True, nullable=False, comment="Name of the permission (e.g. read_patient)")
    description = Column(String(255), nullable=True, comment="Description of the permission")

    roles = relationship("Role", secondary=role_permissions, back_populates="permissions")

class Role(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "auth_roles"
    __table_args__ = {"comment": "System roles (e.g. physician, nurse, researcher, admin)"}

    name = Column(String(50), unique=True, index=True, nullable=False, comment="Name of the role")
    description = Column(String(255), nullable=True, comment="Description of the role")

    users = relationship("User", secondary=user_roles, back_populates="roles")
    permissions = relationship("Permission", secondary=role_permissions, back_populates="roles")

class User(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "auth_users"
    __table_args__ = {"comment": "Core system users including clinical and research personnel"}

    email = Column(String(255), unique=True, index=True, nullable=False, comment="User email address")
    hashed_password = Column(String(255), nullable=False, comment="Plaintext passwords must never be stored")
    name = Column(String(100), nullable=False, comment="Full name of the user")
    is_active = Column(Boolean, default=True, nullable=False, comment="Flag indicating if the user account is active")

    roles = relationship("Role", secondary=user_roles, back_populates="users")
    sessions = relationship("Session", back_populates="user", cascade="all, delete-orphan")
    refresh_tokens = relationship("RefreshToken", back_populates="user", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="user")

class Session(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "auth_sessions"
    __table_args__ = {"comment": "Active user authentication sessions"}

    user_id = Column(ForeignKey("auth_users.id", ondelete="CASCADE"), nullable=False, index=True, comment="Reference to the user")
    token = Column(String(255), unique=True, nullable=False, comment="Active session token")
    expires_at = Column(DateTime(timezone=True), nullable=False, comment="Time the session token expires")
    ip_address = Column(String(45), nullable=True, comment="Client IP address")
    user_agent = Column(Text, nullable=True, comment="Client browser/device agent string")

    user = relationship("User", back_populates="sessions")

class RefreshToken(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "auth_refresh_tokens"
    __table_args__ = {"comment": "User refresh tokens for renewing access tokens"}

    user_id = Column(ForeignKey("auth_users.id", ondelete="CASCADE"), nullable=False, index=True, comment="Reference to the user")
    token = Column(String(255), unique=True, nullable=False, comment="Refresh token string")
    expires_at = Column(DateTime(timezone=True), nullable=False, comment="Time the refresh token expires")
    is_revoked = Column(Boolean, default=False, nullable=False, comment="Flag indicating if the token is revoked")

    user = relationship("User", back_populates="refresh_tokens")

class AuditLog(Base, UUIDMixin):
    __tablename__ = "auth_audit_logs"
    __table_args__ = {"comment": "Audit trail logging changes to sensitive clinical data"}

    user_id = Column(ForeignKey("auth_users.id", ondelete="SET NULL"), nullable=True, index=True, comment="Reference to the user executing the change")
    action = Column(String(100), nullable=False, comment="The event description (e.g. READ_PATIENT, UPDATE_VITALS)")
    table_name = Column(String(100), nullable=False, comment="Name of the impacted database table")
    row_id = Column(String(50), nullable=True, comment="UUID identifier of the modified record")
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, comment="Time of audit event")
    old_values = Column(JSON, nullable=True, comment="Database state before changes")
    new_values = Column(JSON, nullable=True, comment="Database state after changes")

    user = relationship("User", back_populates="audit_logs")
