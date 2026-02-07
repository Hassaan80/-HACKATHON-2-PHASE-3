"""MCP Tool: update_task - Update an existing task's title or description."""

import uuid
from typing import Optional
from sqlmodel import Session, select

from models import Todo

# OpenAI-compatible tool definition
UPDATE_TASK_DEFINITION = {
    "type": "function",
    "function": {
        "name": "update_task",
        "description": "Update an existing task's title or description. Find task by ID or by searching for a task with matching title.",
        "parameters": {
            "type": "object",
            "properties": {
                "task_id": {
                    "type": "string",
                    "description": "Task UUID to update (preferred if known)"
                },
                "current_title": {
                    "type": "string",
                    "description": "Current task title to search for (used if task_id not provided)"
                },
                "title": {
                    "type": "string",
                    "description": "New task title"
                },
                "description": {
                    "type": "string",
                    "description": "New task description"
                }
            },
            "required": []
        }
    }
}


def _find_task_by_title(user_id: uuid.UUID, db: Session, title: str) -> Optional[Todo]:
    """Find a task by title (case-insensitive partial match)."""
    # First try exact match (case-insensitive)
    query = select(Todo).where(
        Todo.user_id == user_id,
        Todo.title.ilike(title)
    )
    task = db.exec(query).first()
    if task:
        return task

    # Try partial match
    query = select(Todo).where(
        Todo.user_id == user_id,
        Todo.title.ilike(f"%{title}%")
    )
    tasks = db.exec(query).all()

    # Return first match if only one, None if ambiguous
    if len(tasks) == 1:
        return tasks[0]

    return None


def update_task(
    user_id: uuid.UUID,
    db: Session,
    task_id: Optional[str] = None,
    current_title: Optional[str] = None,
    title: Optional[str] = None,
    description: Optional[str] = None
) -> dict:
    """
    Update an existing task's title or description.

    Args:
        user_id: The authenticated user's ID
        db: Database session
        task_id: UUID of the task to update
        current_title: Current title to search for (if task_id not provided)
        title: New title for the task
        description: New description for the task

    Returns:
        dict with success status and message
    """
    task = None

    # Find task by ID or title
    if task_id:
        try:
            task_uuid = uuid.UUID(task_id)
            query = select(Todo).where(
                Todo.id == task_uuid,
                Todo.user_id == user_id
            )
            task = db.exec(query).first()
        except ValueError:
            return {
                "success": False,
                "error": "Invalid task ID",
                "message": "The task ID provided is not valid."
            }
    elif current_title:
        task = _find_task_by_title(user_id, db, current_title)

    if not task:
        return {
            "success": False,
            "error": "Task not found",
            "message": "I couldn't find that task. Please check the task name or try listing your tasks first."
        }

    # Validate new values
    if title is not None:
        if len(title.strip()) == 0:
            return {
                "success": False,
                "error": "Empty title",
                "message": "Task title cannot be empty."
            }
        if len(title) > 255:
            return {
                "success": False,
                "error": "Title too long",
                "message": "Task title must be 255 characters or less."
            }

    if description is not None and len(description) > 1000:
        return {
            "success": False,
            "error": "Description too long",
            "message": "Task description must be 1000 characters or less."
        }

    # Apply updates
    old_title = task.title
    changes = []

    if title is not None and title.strip() != task.title:
        task.title = title.strip()
        changes.append(f"title to '{task.title}'")

    if description is not None:
        task.description = description.strip() if description else None
        changes.append("description")

    if not changes:
        return {
            "success": True,
            "task_id": str(task.id),
            "message": "No changes were made to the task."
        }

    db.add(task)
    db.commit()
    db.refresh(task)

    return {
        "success": True,
        "task_id": str(task.id),
        "title": task.title,
        "message": f"Updated {', '.join(changes)} for task '{old_title}'."
    }
