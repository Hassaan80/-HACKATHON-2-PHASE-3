"""MCP Server - Tool execution and routing for AI task management."""

import uuid
import json
from datetime import datetime
from typing import Any
from sqlmodel import Session

from .tools import TOOL_DEFINITIONS, TOOL_FUNCTIONS


def execute_tool(
    tool_name: str,
    arguments: dict,
    user_id: uuid.UUID,
    db: Session
) -> dict:
    """
    Execute an MCP tool by name with the provided arguments.

    Args:
        tool_name: Name of the tool to execute
        arguments: Tool arguments as a dictionary
        user_id: The authenticated user's ID
        db: Database session

    Returns:
        dict with tool execution result
    """
    if tool_name not in TOOL_FUNCTIONS:
        return {
            "success": False,
            "error": f"Unknown tool: {tool_name}",
            "message": f"The tool '{tool_name}' is not available."
        }

    tool_func = TOOL_FUNCTIONS[tool_name]

    try:
        # Execute the tool with user context
        result = tool_func(user_id=user_id, db=db, **arguments)
        return result
    except TypeError as e:
        return {
            "success": False,
            "error": f"Invalid arguments for {tool_name}",
            "message": f"Invalid arguments provided: {str(e)}"
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Tool execution failed",
            "message": f"An error occurred while executing the tool: {str(e)}"
        }


def get_tool_definitions() -> list:
    """Get all available tool definitions in OpenAI format."""
    return TOOL_DEFINITIONS


def format_tool_call(
    tool_call_id: str,
    tool_name: str,
    inputs: dict,
    outputs: dict
) -> dict:
    """
    Format a tool call for storage and response.

    Args:
        tool_call_id: Unique identifier for this tool call
        tool_name: Name of the executed tool
        inputs: Arguments passed to the tool
        outputs: Results from tool execution

    Returns:
        Formatted tool call dictionary
    """
    return {
        "id": tool_call_id,
        "tool": tool_name,
        "inputs": inputs,
        "outputs": outputs,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }


__all__ = [
    "execute_tool",
    "get_tool_definitions",
    "format_tool_call",
    "TOOL_DEFINITIONS"
]
