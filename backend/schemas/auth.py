"""Pydantic schemas for authentication"""

from pydantic import BaseModel, EmailStr
from typing import Optional
import uuid
from datetime import datetime


class SignupSchema(BaseModel):
    """Request schema for user signup"""
    email: EmailStr
    password: str


class LoginSchema(BaseModel):
    """Request schema for user login"""
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Response schema for token"""
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    """Response schema for user data"""
    id: uuid.UUID
    email: str
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True
