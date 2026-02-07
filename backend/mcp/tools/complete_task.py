"""MCP Tool: complete_task - Mark a task as completed or uncompleted."""

import uuid
from typing import Optional
from sqlmodel import Session, select

from models import Todo

# OpenAI-compatible tool definition
COMPLETE_TASK_DEFINITION = {
    "type": "function",
    "function": {
        "name": "complete_task",
        "description": "Mark a task as completed or uncompleted. Find task by ID or by searching for a task with matching title.",
        "parameters": {
            "type": "object",
            "properties": {
                "task_id": {
                    "type": "string",
                    "description": "Task UUID to complete (preferred if known)"
                },
                "title": {
                    "type": "string",
                    "description": "Task title to search for (used if task_id not provided)"
                },
                "completed": {
                    "type": "boolean",
                    "description": "Completion status to set (default: true)"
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
    return None, f"I found multiple tasks matching '{title}': {', '.join(task_names)}. Please be more specific."


def complete_task(
    user_id: uuid.UUID,
    db: Session,
    task_id: Optional[str] = None,
    title: Optional[str] = None,
    completed: bool = True
) -> dict:
    """
    Mark a task as completed or uncompleted.

    Args:
        user_id: The authenticated user's ID
        db: Database session
        task_id: UUID of the task to complete
        title: Title to search for (if task_id not provided)
        completed: Status to set (default True)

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
            "message": "Please specify which task you want to mark as complete."
        }

    if not task:
        return {
            "success": False,
            "error": "Task not found",
            "message": error_msg or "I couldn't find that task."
        }

    # Check if already in desired state
    if task.completed == completed:
        status_word = "completed" if completed else "pending"
        return {
            "success": True,
            "task_id": str(task.id),
            "title": task.title,
            "completed": task.completed,
            "message": f"Task '{task.title}' is already marked as {status_word}."
        }

    # Update completion status
    task.completed = completed
    db.add(task)
    db.commit()
    db.refresh(task)

    if completed:
        message = f"Done! I've marked '{task.title}' as completed."
    else:
        message = f"I've reopened '{task.title}' - it's now back on your pending list."

    return {
        "success": True,
        "task_id": str(task.id),
        "title": task.title,
        "completed": task.completed,
        "message": message
    }
