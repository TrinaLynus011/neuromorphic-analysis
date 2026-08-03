from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.dependencies.db_session import get_db_session
from app.core.security.auth import (
    hash_password, verify_password, create_access_token, create_refresh_token, decode_token
)
from app.database.models.auth import User
from pydantic import BaseModel, EmailStr

router = APIRouter(prefix="/auth", tags=["Authentication"])

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class UserRegister(BaseModel):
    email: EmailStr
    password: str
    name: str

class RefreshRequest(BaseModel):
    refresh_token: str

@router.post("/register", response_model=TokenResponse)
async def register(data: UserRegister, session: AsyncSession = Depends(get_db_session)):
    """Register a new clinical user."""
    # Check if exists
    result = await session.execute(select(User).filter(User.email == data.email))
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="User already registered")

    user = User(
        email=data.email,
        hashed_password=hash_password(data.password),
        name=data.name,
        is_active=True
    )
    session.add(user)
    await session.commit()
    
    access = create_access_token(data={"sub": user.email})
    refresh = create_refresh_token(data={"sub": user.email})
    return {"access_token": access, "refresh_token": refresh}

@router.post("/login", response_model=TokenResponse)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: AsyncSession = Depends(get_db_session)
):
    """Authenticate and fetch OAuth2 bearer tokens."""
    result = await session.execute(select(User).filter(User.email == form_data.username))
    user = result.scalars().first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    access = create_access_token(data={"sub": user.email})
    refresh = create_refresh_token(data={"sub": user.email})
    return {"access_token": access, "refresh_token": refresh}

@router.post("/refresh", response_model=TokenResponse)
async def refresh(data: RefreshRequest):
    """Refresh expired access token using a valid refresh token."""
    try:
        payload = decode_token(data.refresh_token)
        if payload.get("type") != "refresh":
            raise HTTPException(status_code=401, detail="Invalid token type")
        email = payload.get("sub")
    except Exception:
         raise HTTPException(status_code=401, detail="Invalid refresh token")
         
    access = create_access_token(data={"sub": email})
    refresh = create_refresh_token(data={"sub": email})
    return {"access_token": access, "refresh_token": refresh}
