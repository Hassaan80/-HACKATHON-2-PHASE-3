"""Pydantic schemas for todo CRUD operations"""

from pydantic import BaseModel
from typing import Optional
import uuid
from datetime import datetime


class TodoCreateSchema(BaseModel):
    """Request schema for creating a todo"""
    title: str
    description: Optional[str] = None


class TodoUpdateSchema(BaseModel):
    """Request schema for updating a todo"""
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None


class TodoResponseSchema(BaseModel):
    """Response schema for todo"""
    id: uuid.UUID
    title: str
    description: Optional[str]
    completed: bool
    created_at: datetime
    updated_at: Optional[datetime]
    user_id: uuid.UUID

    class Config:
        from_attributes = True
