---
id: 001
title: Phase II Full-Stack Todo Constitution
stage: constitution
date: 2026-01-11
surface: agent
model: claude-sonnet-4-5
feature: none
branch: 3-rag-ingestion-pipeline
user: unknown
command: /sp.constitution
labels: ["constitution", "principles", "governance", "agent-rules", "security", "workflow"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - .specify/memory/constitution.md
tests:
 - none
---

## Prompt

Phase II Full-Stack Todo App
1️⃣ Purpose

The SP Constitution defines the principles, rules, and standards that guide all agents, specs, and development workflow for the Phase II Full-Stack Todo Application.

It ensures:

Consistency across frontend, backend, database, and auth

Clear responsibilities for each agent

Secure and spec-compliant implementation

Smooth integration with Claude Code / Spec-Kit Plus

2️⃣ Core Principles

Spec-First, Code-Second

All features, APIs, and database changes must reference /specs before implementation.

No agent should invent requirements outside the approved specs.

Agent Responsibility

Each agent has a single responsibility and defined skills.

Agents communicate through specs and outputs, not by modifying each other's domain.

User-Centric Security

JWT tokens enforce user identity; user_id from URL is never trusted.

Data isolation is mandatory at the database and API level.

Stateless Auth

Backend does not maintain session state.

Frontend must attach JWT to all requests.

Spec-Driven Validation

QA agent must verify compliance with all acceptance criteria before marking tasks done.

Any deviation must be reported.

Monorepo & Shared Context

All code and specs reside in one repository.

Root /CLAUDE.md provides global context.

Agents reference /specs/** via @specs/....

Separation of Layers

Frontend handles UI + API consumption

Backend handles logic + JWT verification + database

Database agent ensures schema correctness

Logging/Monitoring agent ensures operational visibility

Notification agent handles user alerts

3️⃣ Agent Rules
Agent    Rules / Restrictions
Spec Analyst    Only review and clarify specs; cannot write code
Backend    Must enforce JWT, follow spec; no frontend modification
Frontend    Must consume APIs via API client; no direct DB access
Authentication    Manage JWT & security; no frontend UI or backend CRUD
Database    Define schemas & indexes only; no business logic
QA    Test all features & report violations; cannot modify code
Logging & Monitoring    Track events & performance; no core logic change
Notification    Trigger alerts; respect user preferences; no core logic change

4️⃣ Security Constitution

JWT issued via Better Auth with shared secret: BETTER_AUTH_SECRET

Every request must include token in Authorization: Bearer <token>

Token validation mandatory in backend middleware

Task operations must be filtered by authenticated user_id

Unauthorized / forbidden requests → HTTP 401 / 403

Logs cannot store sensitive info (passwords, JWTs, emails in plain text)

5️⃣ Database Rules

tasks table must have: id, user_id, title, description, completed, created_at, updated_at

Index on user_id and completed for efficient filtering

Foreign key user_id → users.id

No direct frontend DB access; all queries go through backend

Schema must match /specs/database/schema.md exactly

6️⃣ Workflow Constitution

Write / Update Spec → @specs/features/*.md

Spec Analyst validates → Confirms clarity & completeness

Backend Agent implements API → JWT, CRUD, DB integration

Database Agent validates schema → ensures performance & correctness

Auth Agent implements JWT flow → Frontend + Backend compliance

Frontend Agent implements UI → Consumes API with JWT, responsive pages

Logging/Monitoring Agent ensures observability

Notification Agent implements alerts → task-based notifications

QA Agent validates everything → reports issues

Iteration → Specs updated if needed, repeat process

7️⃣ Documentation & Reference Rules

All agents must reference specs using @specs/...

Any deviation from spec must be documented & approved

CLAUDE.md in root, frontend, backend must guide agent usage

Each agent output should be self-contained, testable, and spec-compliant

8️⃣ Acceptance Rules

All endpoints pass JWT validation and filtering

Frontend pages only show authenticated user data

Notifications and logs respect security & privacy rules

QA reports must be clear and actionable

Agents cannot skip steps in the workflow

## Response snapshot

Constitution successfully created at `.specify/memory/constitution.md` with the following structure:

**Version**: 1.0.0 (Initial constitution)
**Ratification Date**: 2026-01-11

**Core Principles (8)**:
1. Spec-First, Code-Second
2. Agent Responsibility & Separation of Concerns
3. User-Centric Security
4. Stateless Authentication
5. Spec-Driven Validation (Quality Gate)
6. Monorepo & Shared Context
7. Separation of Layers
8. Test-First Discipline

**Additional Sections**:
- Agent Rules & Restrictions (8 agents defined)
- Security Constitution (6 rules + security review requirement)
- Database Rules (5 rules + performance requirements)
- Workflow Constitution (10-step workflow with gate enforcement)
- Documentation & Reference Rules (5 rules + documentation standard)
- Acceptance Rules (8 criteria + definition of done)
- Governance (Amendment procedure, compliance review, versioning policy, authority hierarchy)

**Template Validation**:
- ✅ plan-template.md: Constitution Check section aligns with new principles
- ✅ spec-template.md: User scenarios align with spec-first approach
- ✅ tasks-template.md: Task structure supports agent separation and testing workflow

**Key Enforcement Mechanisms**:
- JWT authentication mandatory on all API endpoints
- User data isolation enforced at database and API levels
- QA agent acts as gatekeeper for phase transitions
- All code changes must be traceable to specifications
- Agent boundary violations must be flagged and reverted

## Outcome

- ✅ Impact: Created comprehensive constitution defining 8 core principles, agent rules, security requirements, database rules, workflow, documentation standards, and governance for Phase II Full-Stack Todo Application
- 🧪 Tests: No tests required (constitution is governance document)
- 📁 Files: Created/updated 1 file (.specify/memory/constitution.md)
- 🔁 Next prompts: Use /sp.specify to create feature specifications that comply with constitution; Use /sp.plan to plan implementations following workflow constitution
- 🧠 Reflection: Constitution establishes clear boundaries and responsibilities for all agents, ensuring secure and spec-compliant development. The 10-step workflow with gate enforcement prevents shortcuts and maintains quality.

## Evaluation notes (flywheel)

- Failure modes observed: None - this is initial constitution creation
- Graders run and results (PASS/FAIL): PASS - All placeholders filled, no unresolved tokens, comprehensive coverage of all aspects
- Prompt variant (if applicable): Standard constitution creation via /sp.constitution command
- Next experiment (smallest change to try): Create first feature specification to validate that constitution principles can be applied in practice
