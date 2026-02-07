"""Pydantic schemas for chat API requests and responses."""

from pydantic import BaseModel, Field
from typing import Optional, List, Any
from datetime import datetime
import uuid


class ChatRequest(BaseModel):
    """Request schema for POST /api/chat."""
    message: str = Field(
        ...,
        min_length=1,
        max_length=4000,
        description="User's natural language input"
    )
    conversation_id: Optional[uuid.UUID] = Field(
        default=None,
        description="Existing conversation ID. If omitted, creates new conversation"
    )


class ToolCallSchema(BaseModel):
    """Schema for a single tool invocation."""
    id: str = Field(..., description="Unique tool call identifier")
    tool: str = Field(..., description="Tool name")
    inputs: dict = Field(default_factory=dict, description="Parameters passed to the tool")
    outputs: dict = Field(default_factory=dict, description="Tool execution result")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Execution timestamp")


class ChatResponse(BaseModel):
    """Response schema for POST /api/chat."""
    response: str = Field(..., description="Assistant's natural language response")
    conversation_id: uuid.UUID = Field(..., description="Conversation identifier")
    tool_calls: List[ToolCallSchema] = Field(
        default_factory=list,
        description="List of tools invoked during processing"
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Response timestamp"
    )


class MessageSchema(BaseModel):
    """Schema for a single message in conversation history."""
    id: uuid.UUID
    role: str = Field(..., description="'user' or 'assistant'")
    content: str
    tool_calls: Optional[List[ToolCallSchema]] = None
    created_at: datetime


class ConversationSummary(BaseModel):
    """Summary schema for conversation list."""
    id: uuid.UUID
    title: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    message_count: int = 0


class ConversationListResponse(BaseModel):
    """Response schema for GET /api/chat/conversations."""
    conversations: List[ConversationSummary]
    pagination: dict = Field(
        default_factory=lambda: {"page": 1, "limit": 20, "total": 0, "pages": 0}
    )


class ConversationDetailResponse(BaseModel):
    """Response schema for GET /api/chat/conversations/{id}."""
    conversation: ConversationSummary
    messages: List[MessageSchema]
