# API Contract: Chat Endpoint

**Feature**: 002-todo-ai-chatbot
**Date**: 2026-02-07
**Version**: 1.0.0

## Overview

Single endpoint for all conversational interactions. The frontend communicates exclusively with this endpoint for chat functionality.

---

## Endpoint: POST /api/chat

### Description
Send a user message and receive an AI assistant response with optional tool invocations.

### Authentication
**Required**: Bearer token in Authorization header
```
Authorization: Bearer <jwt_token>
```

### Request

**Content-Type**: `application/json`

**Body**:
```json
{
  "message": "string (required)",
  "conversation_id": "uuid (optional)"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| message | string | Yes | User's natural language input (1-4000 chars) |
| conversation_id | UUID | No | Existing conversation ID. If omitted, creates new conversation |

**Example Request**:
```json
{
  "message": "Add buy groceries to my list",
  "conversation_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### Response

**Content-Type**: `application/json`

**Success Response (200 OK)**:
```json
{
  "response": "string",
  "conversation_id": "uuid",
  "tool_calls": [
    {
      "id": "string",
      "tool": "string",
      "inputs": {},
      "outputs": {},
      "timestamp": "ISO8601"
    }
  ],
  "created_at": "ISO8601"
}
```

| Field | Type | Description |
|-------|------|-------------|
| response | string | Assistant's natural language response |
| conversation_id | UUID | Conversation identifier (use for subsequent messages) |
| tool_calls | array | List of tools invoked during processing |
| created_at | ISO8601 | Response timestamp |

**Example Response**:
```json
{
  "response": "I've added 'buy groceries' to your task list.",
  "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
  "tool_calls": [
    {
      "id": "call_xyz789",
      "tool": "create_task",
      "inputs": {
        "title": "buy groceries"
      },
      "outputs": {
        "success": true,
        "task_id": "661f9511-f39c-52e5-b827-557766551111",
        "message": "Task created successfully"
      },
      "timestamp": "2026-02-07T10:30:45Z"
    }
  ],
  "created_at": "2026-02-07T10:30:46Z"
}
```

### Error Responses

**400 Bad Request** - Invalid input
```json
{
  "detail": "Message is required and must be 1-4000 characters"
}
```

**401 Unauthorized** - Missing or invalid token
```json
{
  "detail": "Not authenticated"
}
```

**403 Forbidden** - Conversation belongs to another user
```json
{
  "detail": "Access denied to this conversation"
}
```

**404 Not Found** - Conversation not found
```json
{
  "detail": "Conversation not found"
}
```

**500 Internal Server Error** - Server/AI error
```json
{
  "detail": "An error occurred processing your request. Please try again."
}
```

**503 Service Unavailable** - AI service down
```json
{
  "detail": "Chat service is temporarily unavailable. Please try again later."
}
```

---

## Endpoint: GET /api/chat/conversations

### Description
List all conversations for the authenticated user.

### Authentication
**Required**: Bearer token

### Request

**Query Parameters**:
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| page | int | 1 | Page number |
| limit | int | 20 | Items per page (max 50) |

### Response

**Success Response (200 OK)**:
```json
{
  "conversations": [
    {
      "id": "uuid",
      "title": "string",
      "created_at": "ISO8601",
      "updated_at": "ISO8601",
      "message_count": 10
    }
  ],
  "pagination": {
    "page": 1,
    "limit": 20,
    "total": 45,
    "pages": 3
  }
}
```

---

## Endpoint: GET /api/chat/conversations/{conversation_id}

### Description
Get a specific conversation with all messages.

### Authentication
**Required**: Bearer token

### Path Parameters
| Parameter | Type | Description |
|-----------|------|-------------|
| conversation_id | UUID | Conversation identifier |

### Query Parameters
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| limit | int | 100 | Max messages to return |
| before | UUID | null | Get messages before this message ID |

### Response

**Success Response (200 OK)**:
```json
{
  "conversation": {
    "id": "uuid",
    "title": "string",
    "created_at": "ISO8601",
    "updated_at": "ISO8601"
  },
  "messages": [
    {
      "id": "uuid",
      "role": "user | assistant",
      "content": "string",
      "tool_calls": [],
      "created_at": "ISO8601"
    }
  ]
}
```

---

## Endpoint: DELETE /api/chat/conversations/{conversation_id}

### Description
Delete a conversation and all its messages.

### Authentication
**Required**: Bearer token

### Response

**Success Response (204 No Content)**

**Error Response (404 Not Found)**:
```json
{
  "detail": "Conversation not found"
}
```

---

## MCP Tools Schema

Tools available to the AI for task operations:

### create_task
```json
{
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
```

### list_tasks
```json
{
  "name": "list_tasks",
  "description": "List the user's tasks with optional filtering",
  "parameters": {
    "type": "object",
    "properties": {
      "completed": {
        "type": "boolean",
        "description": "Filter by completion status (optional)"
      },
      "limit": {
        "type": "integer",
        "description": "Max tasks to return (default 50)"
      }
    },
    "required": []
  }
}
```

### update_task
```json
{
  "name": "update_task",
  "description": "Update an existing task's title or description",
  "parameters": {
    "type": "object",
    "properties": {
      "task_id": {
        "type": "string",
        "description": "Task UUID to update"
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
    "required": ["task_id"]
  }
}
```

### complete_task
```json
{
  "name": "complete_task",
  "description": "Mark a task as completed or uncompleted",
  "parameters": {
    "type": "object",
    "properties": {
      "task_id": {
        "type": "string",
        "description": "Task UUID to complete"
      },
      "completed": {
        "type": "boolean",
        "description": "Completion status (default true)"
      }
    },
    "required": ["task_id"]
  }
}
```

### delete_task
```json
{
  "name": "delete_task",
  "description": "Delete a task from the user's todo list",
  "parameters": {
    "type": "object",
    "properties": {
      "task_id": {
        "type": "string",
        "description": "Task UUID to delete"
      }
    },
    "required": ["task_id"]
  }
}
```

---

## Rate Limiting

| Endpoint | Limit | Window |
|----------|-------|--------|
| POST /api/chat | 30 requests | per minute |
| GET /api/chat/* | 60 requests | per minute |
| DELETE /api/chat/* | 10 requests | per minute |

---

## Security Considerations

1. **User Isolation**: All operations scoped to authenticated user
2. **Input Validation**: Message length limits, UUID validation
3. **Tool Boundaries**: AI cannot access other users' data
4. **Error Messages**: Never expose internal errors to client
5. **Rate Limiting**: Prevent abuse and cost overruns
