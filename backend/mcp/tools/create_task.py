"""MCP Tool: create_task - Create a new task for the user."""

import uuid
from datetime import datetime
from typing import Optional
from sqlmodel import Session

from models import Todo

# OpenAI-compatible tool definition
CREATE_TASK_DEFINITION = {
    "type": "function",
    "function": {
        "name": "create_task",
        "description": "Create a new task for the user's todo list",
        "parameters": {
            "type": "object",
            "properties": {
                "title": {
                    "type": "string",
                    "description": "Task title (required, 1-255 chars)"
                },
                "description": {
                    "type": "string",
                    "description": "Task description (optional, max 1000 chars)"
                }
            },
            "required": ["title"]
        }
    }
}


def create_task(
    user_id: uuid.UUID,
    db: Session,
    title: str,
    description: Optional[str] = None
) -> dict:
    """
    Create a new task for the specified user.

    Args:
        user_id: The authenticated user's ID
        db: Database session
        title: Task title
        description: Optional task description

    Returns:
        dict with success status, task_id, and message
    """
    # Validate inputs
    if not title or len(title.strip()) == 0:
        return {
            "success": False,
            "error": "Task title is required",
            "message": "Please provide a title for the task."
        }

    if len(title) > 255:
        return {
            "success": False,
            "error": "Title too long",
            "message": "Task title must be 255 characters or less."
        }

    if description and len(description) > 1000:
        return {
            "success": False,
            "error": "Description too long",
            "message": "Task description must be 1000 characters or less."
        }

    # Create the task
    task = Todo(
        title=title.strip(),
        description=description.strip() if description else None,
        user_id=user_id,
        completed=False
    )

    db.add(task)
    db.commit()
    db.refresh(task)

    return {
        "success": True,
        "task_id": str(task.id),
        "title": task.title,
        "message": f"Created task: {task.title}"
    }
