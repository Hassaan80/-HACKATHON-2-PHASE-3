# Data Model: Phase III Todo AI Chatbot

**Feature**: 002-todo-ai-chatbot
**Date**: 2026-02-07
**Status**: Complete

## Entity Relationship Diagram

```
┌─────────────┐       ┌─────────────────┐       ┌─────────────┐
│    User     │       │  Conversation   │       │   Message   │
├─────────────┤       ├─────────────────┤       ├─────────────┤
│ id (PK)     │──┐    │ id (PK)         │──┐    │ id (PK)     │
│ email       │  │    │ user_id (FK)    │  │    │ conv_id (FK)│
│ hashed_pass │  └───▶│ title           │  └───▶│ role        │
│ created_at  │       │ created_at      │       │ content     │
│ updated_at  │       │ updated_at      │       │ tool_calls  │
└─────────────┘       └─────────────────┘       │ created_at  │
       │                                        └─────────────┘
       │
       │              ┌─────────────────┐
       │              │      Todo       │
       │              ├─────────────────┤
       └─────────────▶│ id (PK)         │
                      │ user_id (FK)    │
                      │ title           │
                      │ description     │
                      │ completed       │
                      │ created_at      │
                      │ updated_at      │
                      └─────────────────┘
```

## Existing Entities (from Phase II)

### User
Already exists in `backend/models.py`

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, auto-generated | Unique identifier |
| email | String | Unique, indexed | User's email address |
| hashed_password | String | Required | Bcrypt hashed password |
| created_at | DateTime | Auto, server default | Account creation time |
| updated_at | DateTime | Auto, on update | Last modification time |

### Todo
Already exists in `backend/models.py`

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, auto-generated | Unique identifier |
| user_id | UUID | FK → User.id, indexed | Owner reference |
| title | String | Required, max 255 | Task title |
| description | String | Optional, max 1000 | Task description |
| completed | Boolean | Default: False | Completion status |
| created_at | DateTime | Auto, server default | Task creation time |
| updated_at | DateTime | Auto, on update | Last modification time |

---

## New Entities (Phase III)

### Conversation

Represents a chat session between a user and the AI assistant.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, auto-generated | Unique conversation identifier |
| user_id | UUID | FK → User.id, indexed | Owner reference |
| title | String | Optional, max 100 | Auto-generated from first message |
| created_at | DateTime | Auto, server default | Conversation start time |
| updated_at | DateTime | Auto, on update | Last activity time |

**Relationships**:
- `user`: Many-to-one with User
- `messages`: One-to-many with Message

**Indexes**:
- `idx_conversation_user_id` on user_id
- `idx_conversation_updated_at` on updated_at (for sorting)

**SQLModel Definition**:
```python
class Conversation(SQLModel, table=True):
    __tablename__ = "conversation"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="user.id", index=True)
    title: Optional[str] = Field(default=None, max_length=100)
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column_kwargs={"server_default": text("CURRENT_TIMESTAMP")}
    )
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column_kwargs={
            "server_default": text("CURRENT_TIMESTAMP"),
            "onupdate": datetime.utcnow
        }
    )

    # Relationships
    user: "User" = Relationship(back_populates="conversations")
    messages: List["Message"] = Relationship(
        back_populates="conversation",
        sa_relationship_kwargs={"order_by": "Message.created_at"}
    )
```

---

### Message

Represents a single exchange in a conversation (user input or assistant response).

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, auto-generated | Unique message identifier |
| conversation_id | UUID | FK → Conversation.id, indexed | Parent conversation |
| role | String | Required, enum: user/assistant | Message sender |
| content | Text | Required | Message text content |
| tool_calls | JSON | Optional | Tool invocations (assistant only) |
| created_at | DateTime | Auto, server default | Message timestamp |

**Relationships**:
- `conversation`: Many-to-one with Conversation

**Indexes**:
- `idx_message_conversation_id` on conversation_id
- `idx_message_created_at` on created_at (for ordering)

**SQLModel Definition**:
```python
class Message(SQLModel, table=True):
    __tablename__ = "message"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    conversation_id: UUID = Field(foreign_key="conversation.id", index=True)
    role: str = Field(max_length=20)  # "user" | "assistant"
    content: str = Field(sa_column=Column(Text))
    tool_calls: Optional[str] = Field(
        default=None,
        sa_column=Column(Text)  # JSON string
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column_kwargs={"server_default": text("CURRENT_TIMESTAMP")}
    )

    # Relationships
    conversation: "Conversation" = Relationship(back_populates="messages")
```

---

## Tool Call Schema

The `tool_calls` field stores a JSON array of tool invocations:

```json
[
  {
    "id": "call_abc123",
    "tool": "create_task",
    "inputs": {
      "title": "Buy groceries",
      "description": "Milk, eggs, bread"
    },
    "outputs": {
      "success": true,
      "task_id": "550e8400-e29b-41d4-a716-446655440000",
      "message": "Created task: Buy groceries"
    },
    "timestamp": "2026-02-07T10:30:00Z"
  }
]
```

**Tool Call Properties**:

| Property | Type | Description |
|----------|------|-------------|
| id | String | Unique tool call identifier |
| tool | String | Tool name (create_task, list_tasks, etc.) |
| inputs | Object | Parameters passed to the tool |
| outputs | Object | Tool execution result |
| timestamp | ISO DateTime | When the tool was executed |

---

## Validation Rules

### Conversation
- `user_id` must reference an existing user
- `title` auto-generated from first user message if not provided
- Maximum 1000 messages per conversation (soft limit, warn user)

### Message
- `role` must be exactly "user" or "assistant"
- `content` must not be empty
- `tool_calls` only valid when `role` is "assistant"
- Messages must be created in chronological order

---

## State Transitions

### Conversation Lifecycle
```
Created → Active → Archived (future)
```
- **Created**: New conversation with no messages
- **Active**: Has at least one message exchange
- **Archived**: (Future) Soft-deleted or archived

### Message States
Messages are immutable once created. No state transitions.

---

## Migration Script

```sql
-- Add Conversation table
CREATE TABLE conversation (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
    title VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_conversation_user_id ON conversation(user_id);
CREATE INDEX idx_conversation_updated_at ON conversation(updated_at);

-- Add Message table
CREATE TABLE message (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL REFERENCES conversation(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL,
    tool_calls TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_message_conversation_id ON message(conversation_id);
CREATE INDEX idx_message_created_at ON message(created_at);

-- Add conversations relationship to User (optional, for back_populates)
-- No schema change needed, handled by SQLModel relationship
```

---

## Query Patterns

### Get user's conversations (most recent first)
```python
def get_user_conversations(user_id: UUID, db: Session, limit: int = 20):
    return db.exec(
        select(Conversation)
        .where(Conversation.user_id == user_id)
        .order_by(Conversation.updated_at.desc())
        .limit(limit)
    ).all()
```

### Get conversation with messages
```python
def get_conversation_with_messages(conversation_id: UUID, user_id: UUID, db: Session):
    conversation = db.exec(
        select(Conversation)
        .where(Conversation.id == conversation_id)
        .where(Conversation.user_id == user_id)  # Security: user isolation
    ).first()

    if not conversation:
        raise NotFoundError("Conversation not found")

    messages = db.exec(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.asc())
    ).all()

    return conversation, messages
```

### Create message
```python
def create_message(
    conversation_id: UUID,
    role: str,
    content: str,
    tool_calls: Optional[List[dict]] = None,
    db: Session
):
    message = Message(
        conversation_id=conversation_id,
        role=role,
        content=content,
        tool_calls=json.dumps(tool_calls) if tool_calls else None
    )
    db.add(message)
    db.commit()
    db.refresh(message)
    return message
```

---

## Performance Considerations

1. **Indexes**: All foreign keys and query columns indexed
2. **Pagination**: Message queries support limit/offset for long conversations
3. **Eager loading**: Use `selectinload` for messages when loading conversations
4. **Connection pooling**: SQLModel with async engine for concurrent requests
5. **Message pruning**: Future optimization to summarize old messages
