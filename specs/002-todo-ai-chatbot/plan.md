# Implementation Plan: Phase III Todo AI Chatbot

**Branch**: `002-todo-ai-chatbot` | **Date**: 2026-02-07 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/002-todo-ai-chatbot/spec.md`

## Summary

Implement a natural-language Todo Chatbot that enables users to manage their tasks through conversational AI. The system integrates an OpenAI-compatible chat frontend with a FastAPI backend that orchestrates MCP (Model Context Protocol) tools for all task operations. All state is persisted in PostgreSQL, ensuring stateless backend architecture and conversation continuity across restarts.

**Key Technical Approach**:
1. Extend existing FastAPI backend with chat endpoint and AI integration
2. Add Conversation and Message models for persistence
3. Implement MCP tool server with task CRUD operations
4. Create chat UI page in Next.js frontend using AI SDK
5. Connect frontend exclusively to chat endpoint (no direct task API calls)

## Technical Context

**Language/Version**: Python 3.11+ (backend), TypeScript 5.9+ (frontend)
**Primary Dependencies**:
- Backend: FastAPI, SQLModel, OpenAI Python SDK, python-dotenv
- Frontend: Next.js 16, React 19, AI SDK (@ai-sdk/react, @ai-sdk/openai)
**Storage**: PostgreSQL (Neon serverless) via SQLModel ORM
**Testing**: pytest (backend), Jest/Vitest (frontend)
**Target Platform**: Web application (Linux server backend, browser frontend)
**Project Type**: Web application (monorepo with frontend/ and backend/)
**Performance Goals**: <5s response time for chat interactions, 100 concurrent users
**Constraints**: Stateless backend, all mutations via MCP tools, conversation persistence required
**Scale/Scope**: Single authenticated user per conversation, ~1000 messages per conversation

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Evidence |
|-----------|--------|----------|
| I. Spec-First, Code-Second | ✅ PASS | Plan derived from spec.md with 33 functional requirements |
| II. Agent Separation | ✅ PASS | Clear layer boundaries: Frontend → API → AI/MCP → Tools → DB |
| III. User Isolation & Security | ✅ PASS | JWT auth required, user_id validation in all tools |
| IV. Stateless Backend | ✅ PASS | All state in DB (conversations, messages, tasks) |
| V. Spec-Driven Validation | ✅ PASS | 12 success criteria defined for QA validation |
| VI. Monorepo & Shared Context | ✅ PASS | Single repo with frontend/, backend/, specs/ |
| VII. Separation of Layers | ✅ PASS | 5 layers defined: Frontend, API, AI/MCP, Tools, DB |
| VIII. Test-First Discipline | ⚠️ PENDING | Tests to be written before implementation |
| IX. AI & Tool Governance | ✅ PASS | All task mutations via MCP tools only |
| X. Conversation Contract | ✅ PASS | Message storage before/after processing required |

**Gate Status**: ✅ PASS - Proceed to Phase 0

## Project Structure

### Documentation (this feature)

```text
specs/002-todo-ai-chatbot/
├── spec.md              # Feature specification (complete)
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   └── chat-api.md      # Chat endpoint contract
└── tasks.md             # Phase 2 output (/sp.tasks command)
```

### Source Code (repository root)

```text
backend/
├── main.py                    # FastAPI app entry (add chat router)
├── database.py                # Database connection (existing)
├── models.py                  # SQLModel models (add Conversation, Message)
├── security.py                # JWT utilities (existing)
├── requirements.txt           # Dependencies (add openai, anthropic)
├── routers/
│   ├── auth.py                # Auth endpoints (existing)
│   ├── todos.py               # Todo CRUD (existing - keep for direct access)
│   └── chat.py                # NEW: Chat endpoint
├── schemas/
│   ├── auth.py                # Auth schemas (existing)
│   ├── todo.py                # Todo schemas (existing)
│   └── chat.py                # NEW: Chat request/response schemas
├── mcp/                       # NEW: MCP tool implementation
│   ├── __init__.py
│   ├── server.py              # MCP server setup
│   └── tools/
│       ├── __init__.py
│       ├── create_task.py     # Create task tool
│       ├── list_tasks.py      # List tasks tool
│       ├── update_task.py     # Update task tool
│       ├── complete_task.py   # Complete task tool
│       └── delete_task.py     # Delete task tool
└── services/                  # NEW: Business logic services
    ├── __init__.py
    ├── chat_service.py        # Chat orchestration
    └── conversation_service.py # Conversation management

frontend/
├── app/
│   ├── layout.tsx             # Root layout (existing)
│   ├── page.tsx               # Home page (existing)
│   ├── (auth)/                # Auth pages (existing)
│   ├── dashboard/             # Dashboard (existing - keep for legacy)
│   └── chat/                  # NEW: Chat interface
│       ├── page.tsx           # Chat page
│       ├── layout.tsx         # Chat layout
│       └── loading.tsx        # Chat loading state
├── components/
│   ├── ui/                    # Reusable UI (existing)
│   ├── chat/                  # NEW: Chat components
│   │   ├── ChatContainer.tsx  # Main chat container
│   │   ├── ChatMessage.tsx    # Message bubble
│   │   ├── ChatInput.tsx      # Message input
│   │   ├── ToolCallDisplay.tsx # Tool invocation display
│   │   └── ConversationHistory.tsx # History sidebar
│   └── ...
├── hooks/
│   ├── useAuth.ts             # Auth hook (existing)
│   ├── useTasks.ts            # Task hook (existing)
│   └── useChat.ts             # NEW: Chat hook with AI SDK
├── lib/
│   ├── api.ts                 # API client (add chat endpoint)
│   ├── auth.ts                # Auth utilities (existing)
│   └── types.ts               # Types (add chat types)
└── package.json               # Dependencies (add @ai-sdk/react)
```

**Structure Decision**: Extending existing web application structure. Backend adds chat router, MCP tools, and conversation models. Frontend adds chat page and components. Existing todo functionality preserved for backward compatibility.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| MCP Tool Layer | Required by constitution for all task mutations | Direct DB access would violate AI & Tool Governance principle |
| AI Service Integration | Core feature requirement for natural language | Rule-based parsing insufficient for natural language variety |

## Implementation Phases

### Phase 0: Research & Technology Decisions

**Objectives**:
1. Select AI provider and SDK for chat completion
2. Determine MCP implementation approach
3. Define conversation persistence strategy

**Output**: `research.md`

### Phase 1: Design & Contracts

**Objectives**:
1. Design database models for Conversation and Message
2. Define chat API contract
3. Define MCP tool interfaces
4. Create quickstart guide

**Outputs**: `data-model.md`, `contracts/chat-api.md`, `quickstart.md`

### Phase 2: Task Generation

**Objective**: Generate implementation tasks from design artifacts

**Output**: `tasks.md` (via `/sp.tasks` command)

### Phase 3-N: Implementation

**Objective**: Execute tasks following Red-Green-Refactor cycle

**Managed by**: `/sp.implement` command

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         FRONTEND                                 │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────────────┐  │
│  │  Chat Page  │───▶│  useChat()  │───▶│  POST /api/chat     │  │
│  │  (Next.js)  │    │  (AI SDK)   │    │  (Single Endpoint)  │  │
│  └─────────────┘    └─────────────┘    └──────────┬──────────┘  │
└───────────────────────────────────────────────────┼─────────────┘
                                                    │
                                                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                         BACKEND API                              │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │                    Chat Router                               ││
│  │  1. Validate JWT                                            ││
│  │  2. Load/Create Conversation                                ││
│  │  3. Store User Message                                      ││
│  │  4. Call AI Service with MCP Tools                          ││
│  │  5. Store Assistant Response                                ││
│  │  6. Return Response + Tool Calls                            ││
│  └─────────────────────────────────────────────────────────────┘│
└───────────────────────────────────────────────────┬─────────────┘
                                                    │
                    ┌───────────────────────────────┼───────────────┐
                    │                               │               │
                    ▼                               ▼               ▼
┌─────────────────────────┐  ┌─────────────────────────┐  ┌─────────────────┐
│      AI SERVICE         │  │      MCP TOOLS          │  │    DATABASE     │
│  (OpenAI/Anthropic)     │  │  ┌─────────────────┐    │  │                 │
│                         │  │  │  create_task    │    │  │  ┌───────────┐  │
│  - Interpret intent     │  │  │  list_tasks     │────┼──┼─▶│   users   │  │
│  - Select tools         │  │  │  update_task    │    │  │  ├───────────┤  │
│  - Generate response    │  │  │  complete_task  │    │  │  │   todos   │  │
│                         │  │  │  delete_task    │    │  │  ├───────────┤  │
└─────────────────────────┘  │  └─────────────────┘    │  │  │conversations│ │
                             └─────────────────────────┘  │  ├───────────┤  │
                                                          │  │ messages  │  │
                                                          │  └───────────┘  │
                                                          └─────────────────┘
```

## Key Integration Points

### 1. Frontend → Backend
- **Endpoint**: `POST /api/chat`
- **Auth**: Bearer token in Authorization header
- **Request**: `{ message: string, conversation_id?: string }`
- **Response**: `{ response: string, conversation_id: string, tool_calls: ToolCall[] }`

### 2. Backend → AI Service
- **Provider**: OpenAI (GPT-4) or Anthropic (Claude)
- **Method**: Chat completion with tool/function calling
- **Context**: System prompt + conversation history + available tools

### 3. AI Service → MCP Tools
- **Protocol**: Function calling / Tool use
- **Tools**: create_task, list_tasks, update_task, complete_task, delete_task
- **Validation**: All tools validate user_id ownership

### 4. MCP Tools → Database
- **ORM**: SQLModel
- **Models**: User, Todo, Conversation, Message
- **Constraints**: Foreign keys, user isolation

## Risk Mitigation

| Risk | Mitigation |
|------|------------|
| AI service downtime | Graceful error handling, user-friendly messages |
| Token/context limits | Conversation summarization, message pruning |
| Tool execution failures | Atomic operations, rollback on error |
| Cost overruns | Token usage monitoring, rate limiting |
| Prompt injection | Input sanitization, tool boundary enforcement |

## Next Steps

1. **Run `/sp.plan` Phase 0**: Generate `research.md` with technology decisions
2. **Run `/sp.plan` Phase 1**: Generate `data-model.md`, `contracts/`, `quickstart.md`
3. **Run `/sp.tasks`**: Generate implementation tasks
4. **Run `/sp.implement`**: Execute tasks with Red-Green-Refactor cycle
