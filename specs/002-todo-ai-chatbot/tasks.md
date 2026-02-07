# Tasks: Phase III Todo AI Chatbot

**Input**: Design documents from `/specs/002-todo-ai-chatbot/`
**Prerequisites**: plan.md ✅, spec.md ✅, research.md ✅, data-model.md ✅, contracts/chat-api.md ✅

**Organization**: Tasks grouped by user story (US1-US7) for independent implementation and testing.

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2)
- Exact file paths included in descriptions

## Path Conventions

- **Backend**: `backend/` (FastAPI + SQLModel)
- **Frontend**: `frontend/` (Next.js + React)

---

## Phase 1: Setup (Backend Dependencies & Configuration)

**Purpose**: Install new dependencies and configure environment for AI integration

- [x] T001 Add openai>=1.40.0 and anthropic>=0.25.0 to backend/requirements.txt
- [x] T002 [P] Add OPENAI_API_KEY to backend/.env.example and document in quickstart
- [x] T003 [P] Create backend/mcp/__init__.py package structure
- [x] T004 [P] Create backend/services/__init__.py package structure
- [x] T005 [P] Create backend/schemas/chat.py with ChatRequest and ChatResponse schemas

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core models and infrastructure that ALL user stories depend on

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Database Models

- [x] T006 Add Conversation model to backend/models.py per data-model.md schema
- [x] T007 Add Message model to backend/models.py per data-model.md schema
- [x] T008 Add conversations relationship to existing User model in backend/models.py
- [x] T009 Update database initialization to create conversation and message tables

### MCP Tool Definitions

- [x] T010 [P] Create backend/mcp/tools/__init__.py with tool registry and TOOL_DEFINITIONS list
- [x] T011 [P] Implement create_task tool in backend/mcp/tools/create_task.py
- [x] T012 [P] Implement list_tasks tool in backend/mcp/tools/list_tasks.py
- [x] T013 [P] Implement update_task tool in backend/mcp/tools/update_task.py
- [x] T014 [P] Implement complete_task tool in backend/mcp/tools/complete_task.py
- [x] T015 [P] Implement delete_task tool in backend/mcp/tools/delete_task.py
- [x] T016 Create tool executor function in backend/mcp/server.py that routes tool calls to implementations

### Core Services

- [x] T017 Create ConversationService in backend/services/conversation_service.py with create/get/list methods
- [x] T018 Create ChatService in backend/services/chat_service.py with OpenAI integration and tool execution loop

### Chat Router Foundation

- [x] T019 Create backend/routers/chat.py with POST /api/chat endpoint skeleton
- [x] T020 Register chat router in backend/main.py

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - Create Task via Natural Language (Priority: P1) 🎯 MVP

**Goal**: Users can create tasks by typing natural language like "Add buy groceries to my list"

**Independent Test**: Log in, type "Add a task called test task" in chat, verify task appears in user's task list

### Implementation for User Story 1

- [x] T021 [US1] Implement system prompt for task creation in backend/services/chat_service.py
- [x] T022 [US1] Implement POST /api/chat message handling with conversation creation in backend/routers/chat.py
- [x] T023 [US1] Add user message storage before AI processing in backend/routers/chat.py
- [x] T024 [US1] Add assistant response storage after AI processing in backend/routers/chat.py
- [x] T025 [US1] Implement create_task tool execution with user_id validation in backend/mcp/tools/create_task.py
- [x] T026 [US1] Return tool_calls metadata in chat response per contracts/chat-api.md

**Checkpoint**: User Story 1 complete - task creation via chat works independently

---

## Phase 4: User Story 2 - View and List Tasks via Chat (Priority: P2)

**Goal**: Users can ask about tasks using "What's on my list?" or "Show me my todos"

**Independent Test**: Create tasks, type "Show me my tasks", verify all tasks displayed in chat

### Implementation for User Story 2

- [x] T027 [US2] Implement list_tasks tool with completed filter in backend/mcp/tools/list_tasks.py
- [x] T028 [US2] Update system prompt to handle listing requests in backend/services/chat_service.py
- [x] T029 [US2] Format task list response for natural language display in backend/mcp/tools/list_tasks.py
- [x] T030 [US2] Handle empty task list with friendly message

**Checkpoint**: User Story 2 complete - task listing via chat works independently

---

## Phase 5: User Story 3 - Complete Tasks via Chat (Priority: P3)

**Goal**: Users can mark tasks complete using "Mark the groceries task as done"

**Independent Test**: Create task, type "Mark [task] as done", verify status changes to completed

### Implementation for User Story 3

- [x] T031 [US3] Implement complete_task tool with task lookup by title in backend/mcp/tools/complete_task.py
- [x] T032 [US3] Add fuzzy matching for task identification in backend/mcp/tools/complete_task.py
- [x] T033 [US3] Update system prompt to handle completion requests in backend/services/chat_service.py
- [x] T034 [US3] Handle "task not found" scenario with friendly message

**Checkpoint**: User Story 3 complete - task completion via chat works independently

---

## Phase 6: User Story 4 - Update Tasks via Chat (Priority: P4)

**Goal**: Users can update task details using "Change the groceries task title to weekly shopping"

**Independent Test**: Create task, type "Change title of [task] to [new title]", verify update

### Implementation for User Story 4

- [x] T035 [US4] Implement update_task tool with title/description updates in backend/mcp/tools/update_task.py
- [x] T036 [US4] Add task lookup by current title in backend/mcp/tools/update_task.py
- [x] T037 [US4] Update system prompt to handle update requests in backend/services/chat_service.py
- [x] T038 [US4] Validate user ownership before update in backend/mcp/tools/update_task.py

**Checkpoint**: User Story 4 complete - task update via chat works independently

---

## Phase 7: User Story 5 - Delete Tasks via Chat (Priority: P5)

**Goal**: Users can delete tasks using "Remove the groceries task"

**Independent Test**: Create task, type "Delete [task]", confirm deletion, verify task removed

### Implementation for User Story 5

- [x] T039 [US5] Implement delete_task tool with confirmation requirement in backend/mcp/tools/delete_task.py
- [x] T040 [US5] Add task lookup by title in backend/mcp/tools/delete_task.py
- [x] T041 [US5] Update system prompt to handle delete requests with confirmation in backend/services/chat_service.py
- [x] T042 [US5] Validate user ownership before deletion in backend/mcp/tools/delete_task.py

**Checkpoint**: User Story 5 complete - task deletion via chat works independently

---

## Phase 8: User Story 6 - Conversation Continuity (Priority: P6)

**Goal**: Conversation history persists across sessions and server restarts

**Independent Test**: Start conversation, close browser, reopen, verify previous messages visible

### Implementation for User Story 6

- [x] T043 [US6] Implement GET /api/chat/conversations endpoint in backend/routers/chat.py
- [x] T044 [US6] Implement GET /api/chat/conversations/{id} with messages in backend/routers/chat.py
- [x] T045 [US6] Implement DELETE /api/chat/conversations/{id} in backend/routers/chat.py
- [x] T046 [US6] Load conversation history for context in chat requests in backend/services/chat_service.py
- [x] T047 [US6] Implement conversation title auto-generation from first message in backend/services/conversation_service.py
- [x] T048 [US6] Add pagination for message history (limit/before) in backend/routers/chat.py

**Checkpoint**: User Story 6 complete - conversation persistence works independently

---

## Phase 9: User Story 7 - End-to-End Frontend Chat Integration (Priority: P7)

**Goal**: Seamless frontend chat UI communicating exclusively with AI backend

**Independent Test**: Open chat UI, send message, verify request goes to /api/chat, response displays with tool metadata

### Frontend Setup

- [x] T049 [US7] Add @ai-sdk/react to frontend/package.json dependencies
- [x] T050 [P] [US7] Add chat types to frontend/lib/types.ts (ChatMessage, ToolCall, Conversation)
- [x] T051 [P] [US7] Add chat API functions to frontend/lib/api.ts (sendMessage, getConversations, getConversation)

### Chat Components

- [x] T052 [P] [US7] Create ChatMessage component in frontend/components/chat/ChatMessage.tsx
- [x] T053 [P] [US7] Create ChatInput component in frontend/components/chat/ChatInput.tsx
- [x] T054 [P] [US7] Create ToolCallDisplay component in frontend/components/chat/ToolCallDisplay.tsx
- [x] T055 [US7] Create ChatContainer component in frontend/components/chat/ChatContainer.tsx
- [x] T056 [US7] Create ConversationHistory sidebar in frontend/components/chat/ConversationHistory.tsx

### Chat Page

- [x] T057 [US7] Create chat page layout in frontend/app/chat/layout.tsx
- [x] T058 [US7] Create chat page with auth protection in frontend/app/chat/page.tsx
- [x] T059 [US7] Create loading state in frontend/app/chat/loading.tsx
- [x] T060 [US7] Implement useChat hook integration in frontend/hooks/useChat.ts

### Integration

- [x] T061 [US7] Connect ChatContainer to backend /api/chat endpoint with auth headers
- [x] T062 [US7] Display tool invocation metadata in chat responses
- [x] T063 [US7] Handle backend errors with user-friendly messages
- [x] T064 [US7] Add conversation switching functionality

**Checkpoint**: User Story 7 complete - full end-to-end integration works

---

## Phase 10: Polish & Cross-Cutting Concerns

**Purpose**: Quality improvements affecting multiple user stories

- [x] T065 Add rate limiting to POST /api/chat (30/min) in backend/routers/chat.py
- [x] T066 [P] Add input validation (1-4000 chars) for chat messages in backend/schemas/chat.py
- [x] T067 [P] Add graceful AI service error handling (503 response) in backend/services/chat_service.py
- [x] T068 Implement implicit task reference handling ("the last task") in backend/services/chat_service.py
- [x] T069 [P] Add logging for all chat operations in backend/routers/chat.py
- [x] T070 [P] Add navigation link to chat page in frontend layout
- [x] T071 Run quickstart.md validation to verify setup instructions

---

## Dependencies & Execution Order

### Phase Dependencies

```
Phase 1 (Setup) ─────────────────────────┐
                                          │
                                          ▼
Phase 2 (Foundational) ──────────────────┤ BLOCKS ALL USER STORIES
                                          │
           ┌──────────────────────────────┤
           │                              │
           ▼                              ▼
    [Backend Stories]              [Frontend Story]
    US1 (P1) ─► US2 (P2) ─►...        US7 (P7)
                                          │
                                          │
           └──────────────────────────────┤
                                          ▼
                               Phase 10 (Polish)
```

### User Story Dependencies

| User Story | Depends On | Can Parallelize With |
|------------|------------|----------------------|
| US1 (P1) 🎯 | Phase 2 only | - |
| US2 (P2) | Phase 2 only | US1 (different tools) |
| US3 (P3) | Phase 2 only | US1, US2 (different tools) |
| US4 (P4) | Phase 2 only | US1, US2, US3 (different tools) |
| US5 (P5) | Phase 2 only | US1-US4 (different tools) |
| US6 (P6) | Phase 2 only | US1-US5 (different focus) |
| US7 (P7) | Phase 2 + US1 (needs working endpoint) | US2-US6 |

### Within Each Backend Story

1. Tool implementation (if new tool)
2. System prompt update
3. Response handling
4. Error scenarios

### Parallel Opportunities

**Phase 2 (8 parallel tracks possible)**:
```bash
# Track 1: Models
T006, T007, T008, T009

# Track 2-6: Tools (all parallel)
T011 & T012 & T013 & T014 & T015

# Track 7: Services
T017, T018 (sequential)

# Track 8: Router
T019, T020 (sequential)
```

**Phase 9 - Frontend (3 parallel tracks)**:
```bash
# Track 1: Types & API
T050 & T051

# Track 2: Components
T052 & T053 & T054

# Track 3: Pages (after tracks 1-2)
T057, T058, T059, T060
```

---

## Implementation Strategy

### MVP Scope (Minimum Viable Product)

**MVP = Phase 1 + Phase 2 + User Story 1**

Delivers:
- Working chat endpoint
- Task creation via natural language
- Conversation persistence foundation
- ~26 tasks to MVP

**Why**: Task creation (US1) provides core value. Users can immediately capture tasks via chat.

### Incremental Delivery

| Increment | Stories | Cumulative Value |
|-----------|---------|------------------|
| MVP | US1 | Create tasks via chat |
| +1 | US1 + US2 | Create and view tasks |
| +2 | US1-US3 | Full task lifecycle (create, view, complete) |
| +3 | US1-US5 | Complete CRUD operations |
| +4 | US1-US6 | Conversation persistence |
| Complete | US1-US7 | Full frontend integration |

### Suggested Sprint Breakdown

- **Sprint 1**: Phase 1-2 + US1 (MVP) - 26 tasks
- **Sprint 2**: US2-US5 (Backend CRUD) - 16 tasks
- **Sprint 3**: US6-US7 (Persistence + Frontend) - 22 tasks
- **Sprint 4**: Phase 10 (Polish) - 7 tasks

---

## Summary

| Metric | Count |
|--------|-------|
| **Total Tasks** | 71 |
| Phase 1 (Setup) | 5 |
| Phase 2 (Foundational) | 15 |
| US1 (Create Task) | 6 |
| US2 (List Tasks) | 4 |
| US3 (Complete Task) | 4 |
| US4 (Update Task) | 4 |
| US5 (Delete Task) | 4 |
| US6 (Conversation Continuity) | 6 |
| US7 (Frontend Integration) | 16 |
| Phase 10 (Polish) | 7 |
| **Parallel Opportunities** | 28 tasks marked [P] |
| **MVP Task Count** | 26 (Phases 1-2 + US1) |
