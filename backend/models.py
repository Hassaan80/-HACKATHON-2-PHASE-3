"""SQLModel schemas for User, Todo, Conversation, and Message"""

from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship, Column
from datetime import datetime
import uuid
from sqlalchemy import DateTime, func, Text


class UserBase(SQLModel):
    email: str = Field(index=True, unique=True)
    created_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), server_default=func.now())
    )


class User(UserBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    hashed_password: str
    updated_at: Optional[datetime] = Field(
        sa_column=Column(DateTime(timezone=True), onupdate=func.now())
    )

    # Relationship to todos
    todos: List["Todo"] = Relationship(back_populates="owner")
    # Relationship to conversations (Phase III)
    conversations: List["Conversation"] = Relationship(back_populates="user")


class TodoBase(SQLModel):
    title: str
    description: Optional[str] = None
    completed: bool = Field(default=False)
    created_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), server_default=func.now())
    )


class Todo(TodoBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    updated_at: Optional[datetime] = Field(
        sa_column=Column(DateTime(timezone=True), onupdate=func.now())
    )

    # Foreign key to user
    user_id: uuid.UUID = Field(foreign_key="user.id")

    # Relationship back to user
    owner: Optional[User] = Relationship(back_populates="todos")


class TodoCreate(TodoBase):
    pass


class TodoUpdate(SQLModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None


class TodoResponse(TodoBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: Optional[datetime]
    user_id: uuid.UUID


# ============================================================================
# Phase III: Conversation and Message Models
# ============================================================================

class Conversation(SQLModel, table=True):
    """Represents a chat session between a user and the AI assistant."""
    __tablename__ = "conversation"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="user.id", index=True)
    title: Optional[str] = Field(default=None, max_length=100)
    created_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), server_default=func.now())
    )
    updated_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    )

    # Relationships
    user: Optional[User] = Relationship(back_populates="conversations")
    messages: List["Message"] = Relationship(
        back_populates="conversation",
        sa_relationship_kwargs={"order_by": "Message.created_at"}
    )


class Message(SQLModel, table=True):
    """Represents a single exchange in a conversation (user input or assistant response)."""
    __tablename__ = "message"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    conversation_id: uuid.UUID = Field(foreign_key="conversation.id", index=True)
    role: str = Field(max_length=20)  # "user" | "assistant"
    content: str = Field(sa_column=Column(Text))
    tool_calls: Optional[str] = Field(
        default=None,
        sa_column=Column(Text)  # JSON string of tool invocations
    )
    created_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), server_default=func.now())
    )

    # Relationships
    conversation: Optional[Conversation] = Relationship(back_populates="messages")
