"""MCP tool implementations for task management."""

from .create_task import create_task, CREATE_TASK_DEFINITION
from .list_tasks import list_tasks, LIST_TASKS_DEFINITION
from .update_task import update_task, UPDATE_TASK_DEFINITION
from .complete_task import complete_task, COMPLETE_TASK_DEFINITION
from .delete_task import delete_task, DELETE_TASK_DEFINITION

# Tool registry - OpenAI-compatible tool definitions
TOOL_DEFINITIONS = [
    CREATE_TASK_DEFINITION,
    LIST_TASKS_DEFINITION,
    UPDATE_TASK_DEFINITION,
    COMPLETE_TASK_DEFINITION,
    DELETE_TASK_DEFINITION,
]

# Tool function registry for execution
TOOL_FUNCTIONS = {
    "create_task": create_task,
    "list_tasks": list_tasks,
    "update_task": update_task,
    "complete_task": complete_task,
    "delete_task": delete_task,
}

__all__ = [
    "TOOL_DEFINITIONS",
    "TOOL_FUNCTIONS",
    "create_task",
    "list_tasks",
    "update_task",
    "complete_task",
    "delete_task",
]
