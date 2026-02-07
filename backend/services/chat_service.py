"""Chat Service - AI orchestration with OpenAI and tool execution."""

import os
import uuid
import json
from typing import Optional, List
from datetime import datetime
from sqlmodel import Session

from openai import OpenAI

from mcp.server import execute_tool, get_tool_definitions, format_tool_call
from .conversation_service import ConversationService


# System prompt for the Todo AI assistant
SYSTEM_PROMPT = """You are a helpful Todo assistant. You help users manage their tasks through natural conversation.

Your capabilities:
- Create new tasks when users want to add items to their list
- List tasks when users want to see what they have to do
- Mark tasks as complete when users finish something
- Update task titles or descriptions when users want to change them
- Delete tasks when users no longer need them

Guidelines:
- Be friendly and conversational
- When creating tasks, extract the task title from the user's natural language
- When users ask to see their tasks, show them in a clear format
- When users mention completing something, mark the relevant task as done
- If a user's request is ambiguous, ask for clarification
- For delete operations, always confirm before proceeding
- If a task operation fails, explain what went wrong in a friendly way
- Keep responses concise but helpful

You have access to the following tools to manage tasks. Use them appropriately based on user requests."""


class ChatService:
    """Service for AI chat orchestration with tool execution."""

    def __init__(self, db: Session):
        self.db = db
        self.conversation_service = ConversationService(db)
        self.client = self._create_openai_client()

    def _create_openai_client(self) -> Optional[OpenAI]:
        """Create OpenAI client if API key is available."""
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key or api_key.startswith("sk-your"):
            return None
        return OpenAI(api_key=api_key)

    def process_message(
        self,
        user_id: uuid.UUID,
        message: str,
        conversation_id: Optional[uuid.UUID] = None
    ) -> dict:
        """
        Process a user message and generate an AI response.

        Args:
            user_id: The authenticated user's ID
            message: User's natural language message
            conversation_id: Optional existing conversation ID

        Returns:
            dict with response, conversation_id, and tool_calls
        """
        # Get or create conversation
        conversation, is_new = self.conversation_service.get_or_create_conversation(
            user_id, conversation_id
        )

        # Generate title from first message
        if is_new:
            title = self.conversation_service.generate_title_from_message(message)
            self.conversation_service.update_conversation_title(conversation.id, title)

        # Store user message
        self.conversation_service.add_message(
            conversation_id=conversation.id,
            role="user",
            content=message
        )

        # Check if OpenAI client is available
        if not self.client:
            return self._fallback_response(conversation.id, message, user_id)

        # Build conversation history for context
        messages = self._build_message_history(conversation.id)

        # Process with AI
        response_text, tool_calls = self._call_openai(
            messages=messages,
            user_id=user_id
        )

        # Store assistant response
        self.conversation_service.add_message(
            conversation_id=conversation.id,
            role="assistant",
            content=response_text,
            tool_calls=tool_calls if tool_calls else None
        )

        return {
            "response": response_text,
            "conversation_id": conversation.id,
            "tool_calls": tool_calls,
            "created_at": datetime.utcnow()
        }

    def _build_message_history(
        self,
        conversation_id: uuid.UUID,
        limit: int = 20
    ) -> List[dict]:
        """Build message history for OpenAI context."""
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]

        # Get recent messages from conversation
        history = self.conversation_service.get_messages(conversation_id, limit=limit)

        for msg in history:
            messages.append({
                "role": msg.role,
                "content": msg.content
            })

        return messages

    def _call_openai(
        self,
        messages: List[dict],
        user_id: uuid.UUID
    ) -> tuple[str, List[dict]]:
        """
        Call OpenAI with tool support and execute any tool calls.

        Returns:
            Tuple of (response_text, tool_calls_list)
        """
        tool_calls_results = []

        try:
            # Initial API call
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=messages,
                tools=get_tool_definitions(),
                tool_choice="auto",
                max_tokens=1000
            )

            assistant_message = response.choices[0].message

            # Check if we need to execute tools
            if assistant_message.tool_calls:
                # Execute each tool call
                tool_messages = []

                for tool_call in assistant_message.tool_calls:
                    tool_name = tool_call.function.name
                    try:
                        arguments = json.loads(tool_call.function.arguments)
                    except json.JSONDecodeError:
                        arguments = {}

                    # Execute the tool
                    result = execute_tool(
                        tool_name=tool_name,
                        arguments=arguments,
                        user_id=user_id,
                        db=self.db
                    )

                    # Format and store tool call
                    formatted_call = format_tool_call(
                        tool_call_id=tool_call.id,
                        tool_name=tool_name,
                        inputs=arguments,
                        outputs=result
                    )
                    tool_calls_results.append(formatted_call)

                    # Add tool result to messages for follow-up
                    tool_messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(result)
                    })

                # Add assistant message with tool calls
                messages.append({
                    "role": "assistant",
                    "content": assistant_message.content or "",
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments
                            }
                        }
                        for tc in assistant_message.tool_calls
                    ]
                })

                # Add tool results
                messages.extend(tool_messages)

                # Get final response after tool execution
                final_response = self.client.chat.completions.create(
                    model="gpt-4-turbo-preview",
                    messages=messages,
                    max_tokens=500
                )

                return final_response.choices[0].message.content or "", tool_calls_results

            # No tool calls, return direct response
            return assistant_message.content or "", tool_calls_results

        except Exception as e:
            error_msg = f"I encountered an error processing your request. Please try again."
            return error_msg, []

    def _fallback_response(
        self,
        conversation_id: uuid.UUID,
        message: str,
        user_id: uuid.UUID
    ) -> dict:
        """Provide a fallback response when OpenAI is not available."""
        response_text = (
            "I'm sorry, but the AI service is not currently configured. "
            "Please ensure the OPENAI_API_KEY environment variable is set correctly. "
            "In the meantime, you can use the direct task API endpoints."
        )

        # Store the fallback response
        self.conversation_service.add_message(
            conversation_id=conversation_id,
            role="assistant",
            content=response_text
        )

        return {
            "response": response_text,
            "conversation_id": conversation_id,
            "tool_calls": [],
            "created_at": datetime.utcnow()
        }
