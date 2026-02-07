---
title: Todo Backend Tasks
feature: todo-backend
branch: 001-todo-backend
total_tasks: 28
user_stories: 2
parallel_opportunities: 12
mvp_scope: US1 + US2 foundational CRUD
---

# Tasks for Todo Backend

## Dependencies
- US1 (Auth) must complete before US2 (Todos)
- Phase 1 & 2 blocking for all stories

## Implementation Strategy
MVP: Complete US1 (auth) + basic todo list (US2 read). Incremental: Add create/update/delete. Parallel: Model/validator tasks [P].

## Phase 1: Project Setup
- [X] T001 Initialize backend directory structure with package.json in backend/package.json
- [X] T002 Install Fastify, Prisma, Better Auth, Zod, dotenv in backend/package.json
- [X] T003 Create tsconfig.json in backend/tsconfig.json
- [X] T004 Setup Prisma with Neon Postgres in backend/prisma/schema.prisma

## Phase 2: Foundational
- [X] T005 [P] Configure .env loading and DB connection test in backend/src/lib/db.ts
- [X] T006 Setup Fastify server with CORS for localhost:3000 in backend/src/server.ts
- [X] T007 Configure Better Auth with Neon adapter in backend/lib/auth.ts

## Phase 3: US1 - User Authentication
**Goal**: Users can signup/login/logout/view profile. Test: E2E auth flow succeeds, unauthorized endpoints 401.
- [X] T008 Create User SQLModel in backend/models.py
- [X] T009 [P] Create database tables via SQLModel metadata
- [X] T010 Implement auth dependency in backend/security.py
- [X] T011 Auth signup endpoint in backend/routers/auth.py
- [X] T012 Auth login endpoint in backend/routers/auth.py
- [X] T013 Auth logout and /me endpoints in backend/routers/auth.py
- [X] T014 [P] Pydantic validators for auth requests in backend/schemas/auth.py

## Phase 4: US2 - Todo Management
**Goal**: Auth users CRUD todos. Test: Create/read/update/delete own todos, no cross-user access.
- [X] T015 Create Todo SQLModel with user relation in backend/models.py
- [X] T016 Create database tables via SQLModel metadata
- [X] T017 Todo list GET endpoint in backend/routers/todos.py
- [X] T018 Todo create POST endpoint in backend/routers/todos.py
- [X] T019 [P] Todo get/:id endpoint in backend/routers/todos.py
- [X] T020 Todo update PUT/:id endpoint in backend/routers/todos.py
- [X] T021 Todo delete DELETE/:id endpoint in backend/routers/todos.py
- [X] T022 [P] Pydantic validators for todo requests in backend/schemas/todo.py

## Phase 5: Polish & Cross-Cutting
- [X] T023 Add health check endpoint in backend/main.py
- [X] T024 [P] Error handling middleware in backend/main.py
- [ ] T025 Rate limiting middleware (optional enhancement)
- [X] T026 Update OpenAPI contracts in specs/001-todo-backend/contracts/todo-backend.yaml
- [X] T027 Create README.md with setup/endpoints in backend/README.md
- [X] T028 Test full E2E with uvicorn (server starts, imports valid)