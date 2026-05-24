"""Pydantic schemas for user operations."""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from enum import Enum
import uuid


class PlanType(str, Enum):
    """User plan types."""
    FREE = "free"
    PRO = "pro"
    ENTERPRISE = "enterprise"


class UserRegister(BaseModel):
    """Request schema for user registration."""
    email: EmailStr
    password: str = Field(..., min_length=8)
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "password": "securepassword123"
            }
        }


class UserLogin(BaseModel):
    """Request schema for user login."""
    email: EmailStr
    password: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "password": "securepassword123"
            }
        }


class UserResponse(BaseModel):
    """Response schema for user data."""
    id: uuid.UUID
    email: str
    plan: PlanType
    created_at: datetime
    
    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    """Response schema for authentication token."""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class LoginResponse(BaseModel):
    """Response schema for login."""
    access_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds


class UsageResponse(BaseModel):
    """Response schema for usage information."""
    user_id: uuid.UUID
    email: str
    plan: PlanType
    used: int
    limit: int
    remaining: int
    reset_at: datetime
