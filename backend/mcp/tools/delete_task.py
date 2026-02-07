"""MCP Tool: delete_task - Delete a task from the user's todo list."""

import uuid
from typing import Optional
from sqlmodel import Session, select

from models import Todo

# OpenAI-compatible tool definition
DELETE_TASK_DEFINITION = {
    "type": "function",
    "function": {
        "name": "delete_task",
        "description": "Delete a task from the user's todo list. Find task by ID or by searching for a task with matching title.",
        "parameters": {
            "type": "object",
            "properties": {
                "task_id": {
                    "type": "string",
                    "description": "Task UUID to delete (preferred if known)"
                },
                "title": {
                    "type": "string",
                    "description": "Task title to search for (used if task_id not provided)"
                },
                "confirm": {
                    "type": "boolean",
                    "description": "Confirmation flag - must be true to delete (default: false)"
                }
            },
            "required": []
        }
    }
}


def _find_task_by_title(user_id: uuid.UUID, db: Session, title: str) -> tuple[Optional[Todo], Optional[str]]:
    """
    Find a task by title (case-insensitive partial match).
    Returns (task, error_message) tuple.
    """
    # First try exact match (case-insensitive)
    query = select(Todo).where(
        Todo.user_id == user_id,
        Todo.title.ilike(title)
    )
    task = db.exec(query).first()
    if task:
        return task, None

    # Try partial match
    query = select(Todo).where(
        Todo.user_id == user_id,
        Todo.title.ilike(f"%{title}%")
    )
    tasks = db.exec(query).all()

    if len(tasks) == 0:
        return None, f"I couldn't find a task matching '{title}'. Please check the task name or list your tasks to see what's available."

    if len(tasks) == 1:
        return tasks[0], None

    # Multiple matches - need clarification
    task_names = [f"'{t.title}'" for t in tasks[:5]]
    return None, f"I found multiple tasks matching '{title}': {', '.join(task_names)}. Please be more specific about which one to delete."


def delete_task(
    user_id: uuid.UUID,
    db: Session,
    task_id: Optional[str] = None,
    title: Optional[str] = None,
    confirm: bool = False
) -> dict:
    """
    Delete a task from the user's todo list.

    Args:
        user_id: The authenticated user's ID
        db: Database session
        task_id: UUID of the task to delete
        title: Title to search for (if task_id not provided)
        confirm: Must be True to actually delete

    Returns:
        dict with success status and message
    """
    task = None
    error_msg = None

    # Find task by ID or title
    if task_id:
        try:
            task_uuid = uuid.UUID(task_id)
            query = select(Todo).where(
                Todo.id == task_uuid,
                Todo.user_id == user_id
            )
            task = db.exec(query).first()
            if not task:
                error_msg = "Task not found with that ID."
        except ValueError:
            return {
                "success": False,
                "error": "Invalid task ID",
                "message": "The task ID provided is not valid."
            }
    elif title:
        task, error_msg = _find_task_by_title(user_id, db, title)
    else:
        return {
            "success": False,
            "error": "No task specified",
            "message": "Please specify which task you want to delete."
        }

    if not task:
        return {
            "success": False,
            "error": "Task not found",
            "message": error_msg or "I couldn't find that task."
        }

    # If not confirmed, ask for confirmation
    if not confirm:
        return {
            "success": False,
            "needs_confirmation": True,
            "task_id": str(task.id),
            "title": task.title,
            "message": f"Are you sure you want to delete '{task.title}'? This action cannot be undone."
        }

    # Delete the task
    task_title = task.title
    task_id_str = str(task.id)

    db.delete(task)
    db.commit()

    return {
        "success": True,
        "deleted_task_id": task_id_str,
        "title": task_title,
        "message": f"I've deleted the task '{task_title}'."
    }
