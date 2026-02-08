"""Chat router for AI-powered todo management."""

import uuid
import json
import logging
from typing import Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel import Session

from database import get_session
from security import get_current_user
from models import User, Conversation, Message
from schemas.chat import (
    ChatRequest,
    ChatResponse,
    ToolCallSchema,
    ConversationListResponse,
    ConversationDetailResponse,
    ConversationSummary,
    MessageSchema
)
from services.chat_service import ChatService
from services.conversation_service import ConversationService


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
async def send_message(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    """
    Send a chat message and receive an AI response.

    The AI will interpret natural language and execute task operations as needed.
    """
    print(f"\n{'='*60}")
    print(f"[ROUTER] Chat endpoint called")
    print(f"[ROUTER] User: {current_user.id}")
    print(f"[ROUTER] Message: {request.message[:50]}")
    print(f"{'='*60}\n")

    logger.info(f"Chat message from user {current_user.id}: {request.message[:50]}...")

    try:
        print("[ROUTER] Creating ChatService...")
        chat_service = ChatService(db)
        print("[ROUTER] ChatService created, calling process_message...")
        result = chat_service.process_message(
            user_id=current_user.id,
            message=request.message,
            conversation_id=request.conversation_id
        )

        tool_calls = [
            ToolCallSchema(
                id=tc["id"],
                tool=tc["tool"],
                inputs=tc["inputs"],
                outputs=tc["outputs"],
                timestamp=datetime.fromisoformat(tc["timestamp"].replace("Z", "+00:00"))
            )
            for tc in result.get("tool_calls", [])
        ]

        return ChatResponse(
            response=result["response"],
            conversation_id=result["conversation_id"],
            tool_calls=tool_calls,
            created_at=result.get("created_at", datetime.utcnow())
        )

    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        logger.error(f"Chat error: {str(e)}")
        logger.error(f"Full traceback:\n{error_details}")
        print(f"\n{'='*60}")
        print(f"CHAT ERROR:")
        print(f"{error_details}")
        print(f"{'='*60}\n")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Chat error: {str(e)}"
        )


@router.get("/conversations", response_model=ConversationListResponse)
async def list_conversations(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    conversation_service = ConversationService(db)
    conversations, total = conversation_service.list_conversations(
        user_id=current_user.id,
        page=page,
        limit=limit
    )

    conv_summaries = []
    for conv in conversations:
        message_count = conversation_service.get_message_count(conv.id)
        conv_summaries.append(
            ConversationSummary(
                id=conv.id,
                title=conv.title,
                created_at=conv.created_at,
                updated_at=conv.updated_at,
                message_count=message_count
            )
        )

    total_pages = (total + limit - 1) // limit if total > 0 else 0

    return ConversationListResponse(
        conversations=conv_summaries,
        pagination={
            "page": page,
            "limit": limit,
            "total": total,
            "pages": total_pages
        }
    )


@router.get("/conversations/{conversation_id}", response_model=ConversationDetailResponse)
async def get_conversation(
    conversation_id: uuid.UUID,
    limit: int = Query(100, ge=1, le=500),
    before: Optional[uuid.UUID] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    conversation_service = ConversationService(db)

    conversation = conversation_service.get_conversation(
        conversation_id=conversation_id,
        user_id=current_user.id
    )

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    messages = conversation_service.get_messages(
        conversation_id=conversation_id,
        limit=limit,
        before_id=before
    )

    message_schemas = []
    for msg in messages:
        tool_calls = None
        if msg.tool_calls:
            try:
                tool_calls_data = json.loads(msg.tool_calls)
                tool_calls = [
                    ToolCallSchema(
                        id=tc["id"],
                        tool=tc["tool"],
                        inputs=tc.get("inputs", {}),
                        outputs=tc.get("outputs", {}),
                        timestamp=datetime.fromisoformat(tc["timestamp"].replace("Z", "+00:00"))
                    )
                    for tc in tool_calls_data
                ]
            except (json.JSONDecodeError, KeyError):
                pass

        message_schemas.append(
            MessageSchema(
                id=msg.id,
                role=msg.role,
                content=msg.content,
                tool_calls=tool_calls,
                created_at=msg.created_at
            )
        )

    return ConversationDetailResponse(
        conversation=ConversationSummary(
            id=conversation.id,
            title=conversation.title,
            created_at=conversation.created_at,
            updated_at=conversation.updated_at,
            message_count=len(messages)
        ),
        messages=message_schemas
    )


@router.delete("/conversations/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_conversation(
    conversation_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    conversation_service = ConversationService(db)

    success = conversation_service.delete_conversation(
        conversation_id=conversation_id,
        user_id=current_user.id
    )

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    return None

