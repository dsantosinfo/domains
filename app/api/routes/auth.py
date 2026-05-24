"""Authentication API routes."""

from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timedelta
from typing import Annotated

from app.db.session import get_db
from app.models.user import User, PlanType
from app.schemas.user import (
    UserRegister,
    UserLogin,
    UserResponse,
    TokenResponse,
    LoginResponse,
    UsageResponse,
)
from app.core.security import (
    get_password_hash,
    verify_password,
    create_access_token,
)
from app.api.deps import CurrentUser

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(
    db: Annotated[AsyncSession, Depends(get_db)],
    user_data: UserRegister
):
    """
    Register a new user.
    
    Creates a new user account with the free plan.
    Returns an access token for immediate authentication.
    """
    # Check if email already exists
    result = await db.execute(select(User).where(User.email == user_data.email))
    existing_user = result.scalar_one_or_none()
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Validate password strength
    if len(user_data.password) < 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 8 characters long"
        )
    
    # Create new user
    hashed_password = get_password_hash(user_data.password)
    new_user = User(
        email=user_data.email,
        password_hash=hashed_password,
        plan=PlanType.FREE,
        is_active=True,
        is_verified=False,
    )
    
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    
    # Generate access token
    access_token = create_access_token(subject=new_user.id)
    
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse(
            id=new_user.id,
            email=new_user.email,
            plan=new_user.plan,
            created_at=new_user.created_at
        )
    )


@router.post("/login", response_model=LoginResponse)
async def login(
    db: Annotated[AsyncSession, Depends(get_db)],
    credentials: UserLogin
):
    """
    Authenticate user and return access token.
    
    Validates email and password, updates last login timestamp,
    and returns a JWT access token valid for 24 hours.
    """
    # Find user by email
    result = await db.execute(select(User).where(User.email == credentials.email))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Verify password
    if not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    
    # Update last login
    user.last_login_at = datetime.utcnow()
    await db.commit()
    
    # Generate access token
    access_token = create_access_token(subject=user.id)
    
    return LoginResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=86400  # 24 hours in seconds
    )


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: CurrentUser):
    """
    Get current authenticated user information.
    
    Returns user profile data without sensitive information.
    """
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        plan=current_user.plan,
        created_at=current_user.created_at
    )


@router.get("/me/usage", response_model=UsageResponse)
async def get_usage(current_user: CurrentUser, db: Annotated[AsyncSession, Depends(get_db)]):
    """
    Get current user's usage statistics.
    
    Returns daily check count, plan limits, and reset time.
    """
    # Define plan limits
    plan_limits = {
        PlanType.FREE: 50,
        PlanType.PRO: 1000,
        PlanType.ENTERPRISE: -1,  # Unlimited
    }
    
    # Check if daily checks need reset
    now = datetime.utcnow()
    if current_user.daily_checks_reset_at:
        reset_date = current_user.daily_checks_reset_at.replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        # If reset date is in the past, reset at next midnight
        if reset_date <= now:
            next_midnight = now.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
            current_user.daily_checks = 0
            current_user.daily_checks_reset_at = next_midnight
            await db.commit()
    else:
        # First time - set reset to next midnight
        next_midnight = now.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
        current_user.daily_checks_reset_at = next_midnight
        await db.commit()
    
    # Get limit for user's plan
    limit = plan_limits.get(current_user.plan, 50)
    used = current_user.daily_checks
    remaining = limit - used if limit > 0 else -1  # -1 means unlimited
    
    return UsageResponse(
        user_id=current_user.id,
        email=current_user.email,
        plan=current_user.plan,
        used=used,
        limit=limit if limit > 0 else 999999,  # Show large number for unlimited
        remaining=remaining if remaining >= 0 else 999999,
        reset_at=current_user.daily_checks_reset_at
    )
