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
        print(f"[CHAT] OpenAI API key present: {bool(api_key)}")
        if not api_key or api_key.startswith("sk-your") or len(api_key) < 20:
            print(f"[CHAT] OpenAI client NOT created - invalid or missing API key")
            return None
        try:
            client = OpenAI(api_key=api_key)
            print(f"[CHAT] OpenAI client created successfully")
            return client
        except Exception as e:
            print(f"[CHAT] Failed to create OpenAI client: {e}")
            return None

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
        print(f"\n[CHAT] process_message called - user_id={user_id}, message='{message[:50]}'")

        try:
            # Get or create conversation
            print("[CHAT] Getting/creating conversation...")
            conversation, is_new = self.conversation_service.get_or_create_conversation(
                user_id, conversation_id
            )
            print(f"[CHAT] Conversation: {conversation.id}, is_new={is_new}")
        except Exception as e:
            print(f"[CHAT] ERROR in get_or_create_conversation: {e}")
            import traceback
            traceback.print_exc()
            raise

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
            print(f"\n{'='*60}")
            print(f"Calling OpenAI API...")
            print(f"Messages: {len(messages)}")
            print(f"Tools: {len(get_tool_definitions())}")
            print(f"{'='*60}\n")

            # Initial API call - use gpt-4o-mini (cost-effective and widely available)
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                tools=get_tool_definitions(),
                tool_choice="auto",
                max_tokens=1000
            )

            print(f"OpenAI response received")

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
                    model="gpt-4o-mini",
                    messages=messages,
                    max_tokens=500
                )

                return final_response.choices[0].message.content or "", tool_calls_results

            # No tool calls, return direct response
            return assistant_message.content or "", tool_calls_results

        except Exception as e:
            import traceback
            error_type = type(e).__name__
            error_str = str(e)
            print(f"OpenAI Error ({error_type}): {error_str}")
            print(traceback.format_exc())

            # Provide helpful error messages based on error type
            if "insufficient_quota" in error_str or "exceeded your current quota" in error_str:
                error_msg = (
                    "The AI service quota has been exceeded. "
                    "Please add credits to your OpenAI account or contact your administrator. "
                    "You can still use the regular todo features!"
                )
            elif "model_not_found" in error_str or "does not exist" in error_str:
                error_msg = (
                    "The AI model is not available with this API key. "
                    "Please contact your administrator to update the OpenAI configuration."
                )
            elif "invalid_api_key" in error_str or "Incorrect API key" in error_str:
                error_msg = (
                    "The OpenAI API key is invalid. "
                    "Please contact your administrator to configure a valid API key."
                )
            else:
                error_msg = f"I encountered an error: {error_str[:100]}. Please try again or contact support."

            return error_msg, []

    def _fallback_response(
        self,
        conversation_id: uuid.UUID,
        message: str,
        user_id: uuid.UUID
    ) -> dict:
        """Provide a fallback response when OpenAI is not available."""
        print(f"[CHAT] Using fallback response - OpenAI not available")

        # Parse simple commands
        message_lower = message.lower()

        if any(word in message_lower for word in ['create', 'add', 'new']) and 'task' in message_lower:
            response_text = (
                "I'd love to help you create a task, but the AI service isn't configured yet. "
                "You can still create tasks directly using the 'New Task' button above!"
            )
        elif any(word in message_lower for word in ['list', 'show', 'view']) and 'task' in message_lower:
            response_text = (
                "I'd love to show you your tasks, but the AI service isn't configured yet. "
                "You can view all your tasks in the main todo list above!"
            )
        else:
            response_text = (
                "Hello! I'm your Todo AI assistant, but I'm currently offline because the OpenAI API key needs to be configured. "
                "\n\nYou can still use all the regular features:\n"
                "• Create tasks with the 'New Task' button\n"
                "• View and manage tasks in the list above\n"
                "• Mark tasks as complete\n"
                "\nContact your administrator to enable the AI chat feature."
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
