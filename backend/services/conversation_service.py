"""Conversation Service - Manage chat conversations and messages."""

import uuid
import json
from typing import Optional, List
from datetime import datetime
from sqlmodel import Session, select

from models import Conversation, Message


class ConversationService:
    """Service for managing conversations and messages."""

    def __init__(self, db: Session):
        self.db = db

    def create_conversation(
        self,
        user_id: uuid.UUID,
        title: Optional[str] = None
    ) -> Conversation:
        """Create a new conversation for the user."""
        conversation = Conversation(
            user_id=user_id,
            title=title
        )
        self.db.add(conversation)
        self.db.commit()
        self.db.refresh(conversation)
        return conversation

    def get_conversation(
        self,
        conversation_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Optional[Conversation]:
        """Get a conversation by ID, ensuring user ownership."""
        query = select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id
        )
        return self.db.exec(query).first()

    def get_or_create_conversation(
        self,
        user_id: uuid.UUID,
        conversation_id: Optional[uuid.UUID] = None
    ) -> tuple[Conversation, bool]:
        """
        Get existing conversation or create new one.

        Returns:
            Tuple of (conversation, is_new)
        """
        if conversation_id:
            conversation = self.get_conversation(conversation_id, user_id)
            if conversation:
                return conversation, False

        # Create new conversation
        conversation = self.create_conversation(user_id)
        return conversation, True

    def list_conversations(
        self,
        user_id: uuid.UUID,
        page: int = 1,
        limit: int = 20
    ) -> tuple[List[Conversation], int]:
        """
        List conversations for a user with pagination.

        Returns:
            Tuple of (conversations, total_count)
        """
        limit = min(max(1, limit), 50)
        offset = (page - 1) * limit

        # Get total count
        count_query = select(Conversation).where(Conversation.user_id == user_id)
        total = len(self.db.exec(count_query).all())

        # Get paginated results
        query = (
            select(Conversation)
            .where(Conversation.user_id == user_id)
            .order_by(Conversation.updated_at.desc())
            .offset(offset)
            .limit(limit)
        )
        conversations = self.db.exec(query).all()

        return conversations, total

    def delete_conversation(
        self,
        conversation_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> bool:
        """Delete a conversation and all its messages."""
        conversation = self.get_conversation(conversation_id, user_id)
        if not conversation:
            return False

        # Delete all messages first
        messages_query = select(Message).where(
            Message.conversation_id == conversation_id
        )
        messages = self.db.exec(messages_query).all()
        for msg in messages:
            self.db.delete(msg)

        # Delete conversation
        self.db.delete(conversation)
        self.db.commit()
        return True

    def add_message(
        self,
        conversation_id: uuid.UUID,
        role: str,
        content: str,
        tool_calls: Optional[List[dict]] = None
    ) -> Message:
        """Add a message to a conversation."""
        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            tool_calls=json.dumps(tool_calls) if tool_calls else None
        )
        self.db.add(message)

        # Update conversation timestamp
        conv_query = select(Conversation).where(Conversation.id == conversation_id)
        conversation = self.db.exec(conv_query).first()
        if conversation:
            conversation.updated_at = datetime.utcnow()
            self.db.add(conversation)

        self.db.commit()
        self.db.refresh(message)
        return message

    def get_messages(
        self,
        conversation_id: uuid.UUID,
        limit: int = 100,
        before_id: Optional[uuid.UUID] = None
    ) -> List[Message]:
        """Get messages for a conversation in chronological order."""
        query = select(Message).where(Message.conversation_id == conversation_id)

        if before_id:
            # Get message timestamp for cursor
            before_msg = self.db.exec(
                select(Message).where(Message.id == before_id)
            ).first()
            if before_msg:
                query = query.where(Message.created_at < before_msg.created_at)

        query = query.order_by(Message.created_at.asc()).limit(limit)
        return list(self.db.exec(query).all())

    def get_message_count(self, conversation_id: uuid.UUID) -> int:
        """Get the number of messages in a conversation."""
        query = select(Message).where(Message.conversation_id == conversation_id)
        return len(self.db.exec(query).all())

    def update_conversation_title(
        self,
        conversation_id: uuid.UUID,
        title: str
    ) -> None:
        """Update the title of a conversation."""
        query = select(Conversation).where(Conversation.id == conversation_id)
        conversation = self.db.exec(query).first()
        if conversation:
            conversation.title = title[:100] if title else None
            self.db.add(conversation)
            self.db.commit()

    def generate_title_from_message(self, message: str) -> str:
        """Generate a conversation title from the first user message."""
        # Take first 50 chars of message, clean up
        title = message.strip()[:50]
        if len(message) > 50:
            title += "..."
        return title
