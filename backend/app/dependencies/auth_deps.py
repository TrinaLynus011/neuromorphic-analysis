from typing import List, Callable
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.dependencies.db_session import get_db_session
from app.core.security.auth import decode_token
from app.database.models.auth import User, Role, AuditLog
from app.core.logging.logger import logger

security_scheme = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security_scheme),
    session: AsyncSession = Depends(get_db_session)
) -> User:
    """Verifies access token and resolves active database User entity."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = decode_token(credentials.credentials)
        email: str = payload.get("sub")
        token_type: str = payload.get("type")
        if email is None or token_type != "access":
            raise credentials_exception
    except Exception:
        raise credentials_exception
        
    result = await session.execute(select(User).filter(User.email == email))
    user = result.scalars().first()
    if user is None:
        raise credentials_exception
    return user

def require_permissions(required_permissions: List[str]) -> Callable:
    """RBAC validation: Ensures user holds all specified clinical permission permissions."""
    async def permission_dependency(
        current_user: User = Depends(get_current_user),
        session: AsyncSession = Depends(get_db_session)
    ) -> User:
        # Load user roles and permissions
        user_roles_query = (
            select(User)
            .filter(User.id == current_user.id)
            .options(selectinload(User.roles).selectinload(Role.permissions))
        )
        result = await session.execute(user_roles_query)
        # Verify permissions
        user = result.scalars().first()
        user_permissions = set()
        for role in user.roles:
            for perm in role.permissions:
                user_permissions.add(perm.name)
                
        missing = [p for p in required_permissions if p not in user_permissions]
        if missing:
            logger.warn(
                "Access denied: insufficient permission scopes",
                user_id=str(current_user.id),
                missing_scopes=missing
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Missing permission scopes: {missing}"
            )
        return current_user
    return permission_dependency

async def log_clinical_audit(
    action: str,
    table_name: str,
    row_id: str,
    old_values: dict = None,
    new_values: dict = None,
    current_user: User = None,
    session: AsyncSession = None
) -> None:
    """Triggers and writes structured EHR audit records."""
    audit_log = AuditLog(
        user_id=current_user.id if current_user else None,
        action=action,
        table_name=table_name,
        row_id=row_id,
        old_values=old_values,
        new_values=new_values
    )
    if session:
        session.add(audit_log)
        await session.flush()
    logger.info(
        "Clinical Audit Log Written",
        action=action,
        table_name=table_name,
        row_id=row_id,
        executor_user_id=str(current_user.id) if current_user else None
    )
