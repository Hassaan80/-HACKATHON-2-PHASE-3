---
id: 002
title: Phase III MCP Chatbot Constitution Update
stage: constitution
date: 2026-02-07
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: main
user: system
command: /sp.constitution
labels: ["constitution", "phase-iii", "mcp", "chatbot", "governance"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
  - null
---

## Prompt

sp.constitution — Phase III (Advanced Level) Update
Scope

Phase III introduces a natural-language Todo Chatbot using MCP architecture. All todo management is performed through
AI-driven tool invocation with a stateless backend and database-backed persistence.

Core Architectural Rules

The backend server MUST remain stateless.

All state (tasks, conversations, messages) MUST be persisted in the database.

Conversation continuity MUST rely solely on stored history.

Any server instance MUST be able to handle any request independently.

AI & Tool Governance

All task operations MUST be executed via MCP tools.

Direct database mutation outside MCP tools is forbidden.

MCP tools MUST be stateless, deterministic, and database-backed.

MCP tools MUST validate user ownership using user_id.

Conversation Contract

Every user message MUST be stored before processing.

Every assistant response MUST be stored after processing.

Conversation history MUST be reconstructed in strict chronological order.

Conversation resumption after restart is a hard requirement.

API Contract

The chat API MUST expose a single endpoint for conversational interaction.

The endpoint MUST return:

assistant response

conversation identifier

list of MCP tool invocations

The API MUST NOT embed business logic outside tool execution.

Natural Language Expectations

The system MUST correctly handle:

Task creation, listing, updating, completion, and deletion via natural language

Implicit references (e.g., "the last task", "the meeting task")

Multi-step requests within a single message (best effort)

Friendly confirmations for successful actions

Error Handling Rules

Errors MUST be user-friendly and non-technical.

Raw system or stack errors MUST NEVER be exposed.

Ambiguous destructive requests MUST require clarification.

Failed actions MUST NOT partially modify state.

User Isolation & Security

All operations MUST be scoped to a single authenticated user.

Cross-user data access is strictly prohibited.

Identity c referenced conversationally but NEVER modified.

Frontend Constraints

The frontend MUST act as a passive interaction layer.

It MUST NOT interpret intent or call task operations directly.

UI failures MUST NOT affect backend correctness.

Observability Requirements

Each request MUST produce traceable tool invocation metadata.

System behavior MUST be debuggable through stored records alone.

Success Criteria

Phase III is complete when:

Todos are fully manageable via natural language

Conversation context persists across restarts

The system scales horizontally without behavior changes

All task state changes occur exclusively through MCP tools

## Response snapshot

Updated the project constitution from v1.0.0 (Phase II Full-Stack Todo Application) to v2.0.0 (Phase III Natural-Language Todo Chatbot). This is a MAJOR version bump reflecting the architectural paradigm shift to MCP-driven conversational AI.

Key changes:
- Added 2 new core principles: IX. AI & Tool Governance, X. Conversation Contract
- Evolved principles III, IV, VII to encompass MCP architecture requirements
- Added new sections: API Contract, Natural Language Expectations, Success Criteria
- Updated Agent Rules table for MCP-specific roles
- Added Database Rules for conversations/messages tables
- Added Observability Requirements for tool invocation tracing

All 10 principles are now declarative, testable, and use MUST/MUST NOT language. Templates reviewed and confirmed aligned.

## Outcome

- ✅ Impact: Constitution updated to v2.0.0 with Phase III MCP architecture principles
- 🧪 Tests: N/A - governance document
- 📁 Files: .specify/memory/constitution.md
- 🔁 Next prompts: /sp.specify for chat feature, /sp.plan for implementation design
- 🧠 Reflection: Major architectural evolution from CRUD to conversational AI paradigm

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Validate constitution principles during first feature spec
