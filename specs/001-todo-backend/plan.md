# Implementation Plan for Todo Backend (001-todo-backend)

## 1. Scope and Dependencies

### In Scope
- Build a RESTful API for todo management: CREATE, READ (list, single), UPDATE, DELETE todos.
- User authentication and authorization (JWT or session-based).
- Basic CRUD endpoints: `/todos`, `/todos/:id`, `/users/auth`.
- Database persistence with relational schema (todos table with user_id foreign key).
- Integration hooks for the existing Next.js frontend (e.g., API base URL config).
- Minimal setup: server startup, health checks, CORS for frontend.

### Out of Scope
- Advanced features: real-time updates (WebSockets), file uploads, notifications.
- Frontend changes (existing todo UI assumed compatible).
- CI/CD pipelines, Docker deployment.
- Complex querying (filters, pagination beyond basic).
- Admin panel or multi-tenancy.

### External Dependencies
- Database: PostgreSQL (preferred for scalability) or SQLite for dev.
- Auth: Better Auth (modern, TypeScript-first) or Auth.js.
- Framework: Fastify (faster, lower overhead) vs Express (simpler, ecosystem).
- ORM: Prisma (type-safe, migrations).
- No external teams/services initially.

## 2. Key Decisions and Rationale

### Framework: Fastify over Express
- **Options Considered**: Express (mature, middleware-rich), Fastify (schema validation, async-first, 2x faster).
- **Trade-offs**: Fastify has steeper learning curve but better perf/NFRs; Express easier migration.
- **Rationale**: Aligns with modern Node.js (async/await), built-in JSON schema for contracts. Reversible via refactor.

📋 Architectural decision detected: Fastify as API framework — faster perf, schema validation. Document reasoning and tradeoffs? Run `/sp.adr fastify-vs-express`

### Auth: Better Auth
- **Options**: Better Auth (plug-and-play, DB-agnostic), Clerk/Auth0 (managed), custom JWT.
- **Trade-offs**: Better Auth adds dependency but handles sessions/JWT/OAuth; custom more control but error-prone.
- **Rationale**: Simplifies auth boilerplate, TypeScript support. Integrates with Prisma.

📋 Architectural decision detected: Better Auth for user management — reduces boilerplate, secure defaults. Document? Run `/sp.adr better-auth-setup`

### ORM/DB: Prisma + PostgreSQL
- **Options**: Prisma (DX), Drizzle (lightweight), raw SQL.
- **Trade-offs**: Prisma abstracts SQL but generates large schemas; Drizzle closer to SQL.
- **Rationale**: Type-safe queries, easy migrations, fits todo schema.

### Deployment: Node.js + PM2/Render/Vercel
- Simple process manager for prod.

## 3. Interfaces and API Contracts

### Public APIs (OpenAPI v3 spec planned in contracts/todo-backend.yaml)
- **POST /api/auth/signin**: `{ email: string, password: string }` → `{ token: string, user: {id, email} }` | 401 Unauthorized.
- **POST /api/auth/signup**: Similar.
- **GET /api/todos**: `{ userId: string (header) }` → `Todo[]` | 401.
- **POST /api/todos**: `{ title: string, completed?: boolean }` → `Todo` | 201 | 400 Bad Request.
- **PUT /api/todos/:id**: `{ title?: string, completed?: boolean }` → `Todo` | 200 | 404 Not Found.
- **DELETE /api/todos/:id**: → 204 | 404.
- **Versioning**: `/v1/` prefix.
- **Idempotency**: POST supports `Idempotency-Key` header.
- **Timeouts/Retries**: 30s timeout, client retries on 5xx.
- **Errors**: `{ error: string, code: string }` (e.g., VALIDATION_ERROR: 400).

## 4. Non-Functional Requirements (NFRs) and Budgets
- **Performance**: p95 < 200ms, 1000 req/s (Fastify + Prisma caching).
- **Reliability**: 99.5% uptime, error budget 0.5%.
- **Security**: JWT HS256, rate limiting (5 req/s/IP), CORS (frontend origin), input validation (Zod/Fastify schemas).
- **Cost**: <$5/mo dev (SQLite), $10/mo prod (Postgres on Neon/Supabase).

## 5. Data Management and Migration
- **Source of Truth**: Relational DB.
- **Schema** (todos: id, userId, title, completed, createdAt, updatedAt).
- **Migration**: Prisma migrate dev/deploy.
- **Retention**: Todos soft-delete (deletedAt), 30d purge.
- **Backup**: DB snapshots.

## 6. Operational Readiness
- **Observability**: Pino logger (structured), Prometheus metrics.
- **Alerting**: Error rate >5%, latency >500ms.
- **Runbooks**: Restart server, DB restore.
- **Deployment**: `npm run build && pm2 start`, feature flags via env.
- **Health**: `/health` endpoint.

## 7. Risk Analysis and Mitigation
- **Risk 1**: Auth misconfig → public todos. *Mitigation*: Seed test users, integration tests.
- **Risk 2**: DB perf bottleneck. *Mitigation*: Index userId/title, query limits.
- **Risk 3**: Frontend-API mismatch. *Mitigation*: OpenAPI gen client, contract tests.

## 8. Evaluation and Validation
- **DoD**:
  - [ ] All endpoints 200/201/4xx/5xx tested (Postman/Newman).
  - [ ] E2E: Signup → create todo → list → update → delete.
  - [ ] Schema validated (Prisma generate).
  - [ ] No secrets in code.
- **Validation**: Zod schemas, unit tests (Jest/Vitest).

## 9. Artifacts Generated
- **data-model.md**: Below.
- **contracts/todo-backend.yaml**: OpenAPI stub (generate full later).
- **quickstart.md**: Setup guide.
- **research.md**: Better Auth + Fastify integration notes.

### data-model.md
# Todo Data Model

## Tables
- users: id (uuid PK), email (unique), passwordHash, createdAt
- todos: id (uuid PK), userId (FK), title (varchar), completed (bool), createdAt, updatedAt

## Indexes
- todos_userId_idx
- todos_title_idx (partial)

### contracts/todo-backend.yaml (stub)
```yaml
openapi: 3.0.0
info: { title: Todo API, version: 1.0.0 }
paths:
  /api/todos: { get: {...}, post: {...} }
```

### quickstart.md
# Quickstart
1. npm init -y && npm i fastify prisma @better-auth/core ...
2. npx prisma init --datasource-provider postgresql
3. Define schema.prisma
4. npx prisma migrate dev
5. node server.js

## Step-by-Step Tasks (Ready for /sp.tasks)
1. Initialize backend dir: `backend/package.json`, `backend/prisma/schema.prisma`.
2. Setup Fastify server with CORS, auth middleware.
3. Implement Prisma models/migrations.
4. Add Better Auth plugin.
5. CRUD routes with Zod validation.
6. Tests: unit + integration.
7. Env config, health checks.
8. OpenAPI docs.

### Critical Files for Implementation
- C:/Users/hp/Desktop/hackthon 2/backend/server.ts - Core Fastify app setup and routes.
- C:/Users/hp/Desktop/hackthon 2/backend/prisma/schema.prisma - DB models and relations.
- C:/Users/hp/Desktop/hackthon 2/backend/lib/auth.ts - Better Auth config and middleware.
- C:/Users/hp/Desktop/hackthon 2/backend/routes/todos.ts - Todo CRUD handlers.
- C:/Users/hp/Desktop/hackthon 2/frontend/next.config.js - Update API proxy/baseURL (existing, to modify).