# Research: Phase III Todo AI Chatbot

**Feature**: 002-todo-ai-chatbot
**Date**: 2026-02-07
**Status**: Complete

## Research Questions

1. Which AI provider and SDK to use for chat completion with tool calling?
2. How to implement MCP tools in Python/FastAPI?
3. How to persist conversations and messages efficiently?
4. How to integrate AI SDK in Next.js frontend?

---

## Decision 1: AI Provider and SDK

### Decision
Use **OpenAI Python SDK** with **GPT-4** for backend AI orchestration, with Anthropic Claude as a fallback option.

### Rationale
- OpenAI has mature function/tool calling support
- Well-documented Python SDK (`openai>=1.0`)
- GPT-4 excels at understanding natural language intent
- Lower latency than some alternatives
- Anthropic Claude can be used as alternative (similar API patterns)

### Alternatives Considered

| Option | Pros | Cons | Rejected Because |
|--------|------|------|------------------|
| Anthropic Claude | Better at following instructions | Slightly different tool format | Can be fallback, but OpenAI more mature for tools |
| Local LLM (Ollama) | No API costs, privacy | Lower quality, slower, requires GPU | Quality insufficient for reliable tool selection |
| LangChain | Many integrations | Complexity, abstraction overhead | Too heavy for our simple use case |
| Direct HTTP calls | No SDK dependency | More code, handle edge cases | SDK handles retries, streaming, errors |

### Implementation Notes
```python
# backend/requirements.txt
openai>=1.40.0
anthropic>=0.25.0  # fallback

# Usage pattern
from openai import OpenAI
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

response = client.chat.completions.create(
    model="gpt-4-turbo-preview",
    messages=[...],
    tools=[...],
    tool_choice="auto"
)
```

---

## Decision 2: MCP Tool Implementation

### Decision
Implement MCP tools as **Python functions with OpenAI-compatible tool definitions**, not using the full MCP protocol server.

### Rationale
- OpenAI/Anthropic function calling IS the tool calling mechanism
- Full MCP server adds complexity without benefit for single-service architecture
- Tools are simple CRUD operations, not complex orchestration
- Keeps architecture simple and maintainable

### Alternatives Considered

| Option | Pros | Cons | Rejected Because |
|--------|------|------|------------------|
| Full MCP Server | Standard protocol | Overkill for our use case, complex setup | Too complex for 5 simple tools |
| LangChain Tools | Pre-built abstractions | Heavy dependency, learning curve | Adds complexity without value |
| Custom tool framework | Full control | Reinventing the wheel | OpenAI format is sufficient |

### Implementation Notes
```python
# Tool definition format (OpenAI compatible)
tools = [
    {
        "type": "function",
        "function": {
            "name": "create_task",
            "description": "Create a new task for the user",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Task title"},
                    "description": {"type": "string", "description": "Task description"}
                },
                "required": ["title"]
            }
        }
    },
    # ... other tools
]

# Tool execution
def execute_tool(tool_name: str, arguments: dict, user_id: UUID, db: Session):
    if tool_name == "create_task":
        return create_task(user_id=user_id, db=db, **arguments)
    # ... other tools
```

---

## Decision 3: Conversation Persistence Strategy

### Decision
Use **SQLModel with Conversation and Message tables**, loading full conversation history per request (with pagination for very long conversations).

### Rationale
- SQLModel already used in project (consistency)
- Simple relational model fits our data
- Easy to query and maintain
- Supports conversation resumption after restart

### Alternatives Considered

| Option | Pros | Cons | Rejected Because |
|--------|------|------|------------------|
| Redis | Fast, in-memory | Not durable, adds infra | Doesn't survive restarts |
| MongoDB | Flexible schema | Different DB tech, complexity | SQLModel/PostgreSQL already working |
| File-based | Simple | Not queryable, not scalable | Poor for multi-instance deployment |
| Embeddings/Vector DB | Semantic search | Overkill, adds complexity | We need chronological, not semantic access |

### Implementation Notes
```python
# Conversation model
class Conversation(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="user.id", index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    messages: List["Message"] = Relationship(back_populates="conversation")

# Message model
class Message(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    conversation_id: UUID = Field(foreign_key="conversation.id", index=True)
    role: str  # "user" | "assistant"
    content: str
    tool_calls: Optional[str] = None  # JSON string of tool calls
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

---

## Decision 4: Frontend AI Integration

### Decision
Use **Vercel AI SDK** (`@ai-sdk/react`) with custom backend endpoint, NOT the AI SDK's built-in providers.

### Rationale
- AI SDK provides `useChat` hook with streaming support
- Works with any backend that follows the AI SDK streaming protocol
- Already designed for Next.js integration
- Handles message state, loading, errors automatically

### Alternatives Considered

| Option | Pros | Cons | Rejected Because |
|--------|------|------|------------------|
| Custom fetch + useState | Full control | More code, handle streaming manually | Reinventing the wheel |
| AI SDK with OpenAI provider | Simpler setup | Bypasses our backend, no tool visibility | Need backend for auth and tool execution |
| SWR/React Query | Good for REST | Not designed for chat/streaming | Poor fit for conversational UX |
| Socket.io | Real-time | Overkill, stateful connection | Our stateless requirement |

### Implementation Notes
```typescript
// Frontend usage with custom endpoint
import { useChat } from '@ai-sdk/react';

export function ChatContainer() {
  const { messages, input, handleInputChange, handleSubmit, isLoading } = useChat({
    api: '/api/chat',  // Our FastAPI backend (proxied)
    headers: {
      Authorization: `Bearer ${token}`
    }
  });

  return (
    <div>
      {messages.map(m => <ChatMessage key={m.id} message={m} />)}
      <ChatInput
        value={input}
        onChange={handleInputChange}
        onSubmit={handleSubmit}
        disabled={isLoading}
      />
    </div>
  );
}
```

---

## Decision 5: Backend Response Format

### Decision
Use **AI SDK compatible streaming format** for real-time responses, with tool call metadata in the stream.

### Rationale
- Enables real-time response display
- AI SDK handles parsing automatically
- Better UX than waiting for full response
- Standard format for interoperability

### Implementation Notes
```python
# Streaming response format (Server-Sent Events)
async def stream_chat_response(messages, tools, user_id, db):
    async for chunk in openai_stream:
        if chunk.choices[0].delta.content:
            yield f"0:{json.dumps(chunk.choices[0].delta.content)}\n"
        if chunk.choices[0].delta.tool_calls:
            # Execute tool and stream result
            tool_result = execute_tool(...)
            yield f"9:{json.dumps(tool_result)}\n"

    # Final message with metadata
    yield f"d:{json.dumps({'finishReason': 'stop'})}\n"
```

---

## Technology Stack Summary

| Component | Technology | Version |
|-----------|------------|---------|
| Backend Framework | FastAPI | 0.109+ |
| Backend AI SDK | OpenAI Python | 1.40+ |
| Database ORM | SQLModel | 0.0.14+ |
| Database | PostgreSQL (Neon) | 15+ |
| Frontend Framework | Next.js | 16+ |
| Frontend AI SDK | @ai-sdk/react | 3.0+ |
| Authentication | JWT (PyJWT) | existing |

---

## Environment Variables Required

```env
# Backend (.env)
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...  # optional fallback
DATABASE_URL=postgresql://...
SECRET_KEY=...  # existing

# Frontend (.env.local)
NEXT_PUBLIC_API_URL=http://localhost:8001/api
```

---

## Open Questions Resolved

| Question | Resolution |
|----------|------------|
| Stream vs non-stream? | Stream for better UX |
| GPT-4 vs GPT-3.5? | GPT-4 for better tool selection |
| Full MCP vs function calling? | Function calling (simpler) |
| Separate chat DB vs same DB? | Same PostgreSQL DB |
| AI SDK provider vs custom endpoint? | Custom endpoint for control |
