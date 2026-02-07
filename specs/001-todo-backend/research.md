# Research for Todo Backend

## Better Auth + Fastify Integration
- Decision: Use Better Auth v0.4+ with Fastify plugin.
- Rationale: Official plugin available, handles sessions/DB adapter.
- Alternatives: Custom middleware (more work).

## Prisma + Neon Postgres
- Decision: Prisma client with Neon connection string.
- Rationale: Neon serverless Postgres compatible, Prisma drivers support pg.
- Alternatives: pg library direct (less DX).