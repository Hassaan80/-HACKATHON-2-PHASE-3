"""MCP Tool: list_tasks - List the user's tasks with optional filtering."""

import uuid
from typing import Optional, List
from sqlmodel import Session, select

from models import Todo

# OpenAI-compatible tool definition
LIST_TASKS_DEFINITION = {
    "type": "function",
    "function": {
        "name": "list_tasks",
        "description": "List the user's tasks with optional filtering by completion status",
        "parameters": {
            "type": "object",
            "properties": {
                "completed": {
                    "type": "boolean",
                    "description": "Filter by completion status. True=completed only, False=pending only, omit=all tasks"
                },
                "limit": {
                    "type": "integer",
                    "description": "Max tasks to return (default 50, max 100)"
                }
            },
            "required": []
        }
    }
}


def list_tasks(
    user_id: uuid.UUID,
    db: Session,
    completed: Optional[bool] = None,
    limit: int = 50
) -> dict:
    """
    List tasks for the specified user with optional filtering.

    Args:
        user_id: The authenticated user's ID
        db: Database session
        completed: Optional filter - True for completed, False for pending, None for all
        limit: Maximum number of tasks to return

    Returns:
        dict with success status, tasks list, and formatted message
    """
    # Validate limit
    limit = min(max(1, limit), 100)

    # Build query
    query = select(Todo).where(Todo.user_id == user_id)

    if completed is not None:
        query = query.where(Todo.completed == completed)

    query = query.order_by(Todo.created_at.desc()).limit(limit)

    # Execute query
    tasks = db.exec(query).all()

    # Format task list for response
    task_list = []
    for task in tasks:
        task_list.append({
            "id": str(task.id),
            "title": task.title,
            "description": task.description,
            "completed": task.completed,
            "created_at": task.created_at.isoformat() if task.created_at else None
        })

    # Generate natural language summary
    total_count = len(task_list)
    completed_count = sum(1 for t in task_list if t["completed"])
    pending_count = total_count - completed_count

    if total_count == 0:
        if completed is None:
            message = "You don't have any tasks yet."
        elif completed:
            message = "You don't have any completed tasks."
        else:
            message = "You don't have any pending tasks. Great job!"
    else:
        if completed is None:
            message = f"You have {total_count} task(s): {pending_count} pending, {completed_count} completed."
        elif completed:
            message = f"You have {completed_count} completed task(s)."
        else:
            message = f"You have {pending_count} pending task(s)."

    return {
        "success": True,
        "tasks": task_list,
        "count": total_count,
        "pending_count": pending_count,
        "completed_count": completed_count,
        "message": message
    }
