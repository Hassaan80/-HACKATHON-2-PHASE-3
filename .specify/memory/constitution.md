<!--
Sync Impact Report:
- Version: 1.0.0 → 2.0.0 (MAJOR)
- Project: Phase III Natural-Language Todo Chatbot
- Modified Principles:
  - "Spec-First, Code-Second" → Retained (I)
  - "Agent Responsibility & Separation of Concerns" → Retained (II)
  - "User-Centric Security" → Evolved to "User Isolation & Security" (III) - expanded for MCP context
  - "Stateless Authentication" → Evolved to "Stateless Backend Architecture" (IV) - broader scope
  - "Spec-Driven Validation" → Retained (V)
  - "Monorepo & Shared Context" → Retained (VI)
  - "Separation of Layers" → Evolved to include AI/MCP layer (VII)
  - "Test-First Discipline" → Retained (VIII)
- Added Sections:
  - AI & Tool Governance (new core principle IX)
  - Conversation Contract (new core principle X)
  - API Contract (single endpoint architecture)
  - Natural Language Expectations
  - Frontend Constraints (MCP-specific)
  - Success Criteria (Phase III completion)
- Removed Sections:
  - Phase II-specific agent rules table (replaced with MCP-focused rules)
- Templates Status:
  - ✅ plan-template.md: Reviewed - Constitution Check aligns with updated principles
  - ✅ spec-template.md: Reviewed - User scenarios support conversational interactions
  - ✅ tasks-template.md: Reviewed - Task structure supports MCP-driven implementation
- Follow-up TODOs:
  - None - all placeholders filled with concrete values
-->

# Phase III Natural-Language Todo Chatbot Constitution

## Core Principles

### I. Spec-First, Code-Second

All features, APIs, and database changes MUST reference `/specs/` before implementation. No agent shall invent requirements outside the approved specifications. Every code change must be traceable back to a specification document.

**Rationale**: This ensures consistency, prevents scope creep, and maintains a single source of truth for requirements. All stakeholders can review specifications before implementation begins, reducing rework and misalignment.

### II. Agent Responsibility & Separation of Concerns

Each agent has a single, well-defined responsibility and specific skills. Agents communicate through specifications and outputs, not by modifying each other's domain. Cross-domain changes require explicit coordination through the spec workflow.

**Rationale**: Clear boundaries prevent conflicts, enable parallel work, and make debugging simpler. When issues arise, responsibility is unambiguous. This principle enables scalable team collaboration and maintains system integrity.

### III. User Isolation & Security

All operations MUST be scoped to a single authenticated user. Cross-user data access is strictly prohibited. Identity context MAY be referenced conversationally but MUST NEVER be modified by user input. `user_id` from URL parameters is NEVER trusted; only JWT-validated identity is authoritative.

**Non-Negotiable Rules**:
- All task operations MUST validate user ownership using `user_id` from authenticated context
- Data isolation is MANDATORY at both the database and API level
- Every operation must verify the authenticated user's authorization before accessing or modifying data
- Identity context MUST be injected server-side, never from client requests

**Rationale**: Security cannot be layered on afterward. By enforcing authentication and authorization at every layer, we prevent data leaks, unauthorized access, and privilege escalation attacks.

### IV. Stateless Backend Architecture

The backend server MUST remain stateless. All state (tasks, conversations, messages) MUST be persisted in the database. Any server instance MUST be able to handle any request independently.

**Non-Negotiable Rules**:
- The backend does NOT maintain session state
- Conversation continuity MUST rely solely on stored history
- Horizontal scaling MUST NOT affect system behavior
- The frontend MUST attach JWT to all requests via `Authorization: Bearer <token>` header
- Token validation is mandatory in backend middleware

**Rationale**: Stateless architecture enables horizontal scaling, simplifies deployment, and ensures reliability. Any request can be handled by any server instance without coordination overhead.

### V. Spec-Driven Validation (Quality Gate)

The QA agent MUST verify compliance with all acceptance criteria before marking tasks done. Any deviation from the specification MUST be reported and documented. No feature is complete until it passes all defined acceptance criteria.

**Rationale**: Quality cannot be inspected in at the end. Continuous validation against specifications ensures that what is built matches what was designed, reducing technical debt and post-deployment issues.

### VI. Monorepo & Shared Context

All code and specifications reside in one repository. Root `/CLAUDE.md` provides global context. Agents reference specifications via `@specs/...` notation. Version control and documentation are unified.

**Rationale**: A monorepo simplifies dependency management, ensures consistent versioning, and enables atomic commits across multiple components. Shared context prevents duplication and miscommunication.

### VII. Separation of Layers

- **Frontend**: Handles UI + conversation display only; MUST NOT interpret intent or call task operations directly
- **Backend API**: Handles request routing + authentication + database operations
- **AI/MCP Layer**: Handles natural language interpretation + tool orchestration
- **MCP Tools**: Handle all task mutations; database operations occur ONLY through tools
- **Database**: Persistent storage for tasks, conversations, and messages

Each layer has clear responsibilities and does NOT cross boundaries. UI failures MUST NOT affect backend correctness.

**Rationale**: Layer separation enables independent testing, technology substitution, and parallel development. It also makes the system easier to understand, maintain, and scale.

### VIII. Test-First Discipline

Tests MUST be written before implementation. Follow the Red-Green-Refactor cycle: Write failing test → Implement feature → Refactor. Integration tests are required for new library contracts, contract changes, inter-service communication, and shared schemas.

**Rationale**: Test-first development catches design flaws early, provides living documentation, and gives confidence for refactoring. It ensures that code is testable by design, not by accident.

### IX. AI & Tool Governance

All task operations MUST be executed via MCP tools. Direct database mutation outside MCP tools is forbidden.

**Non-Negotiable Rules**:
- MCP tools MUST be stateless, deterministic, and database-backed
- MCP tools MUST validate user ownership using `user_id`
- MCP tools MUST return structured results suitable for AI interpretation
- Business logic MUST reside in tools, NOT in the API layer or AI prompts
- Tool invocation metadata MUST be logged for observability

**Rationale**: Centralizing all mutations through MCP tools ensures consistency, enables audit trails, and prevents scattered business logic. It also enables the AI to operate within well-defined boundaries.

### X. Conversation Contract

Every user message MUST be stored before processing. Every assistant response MUST be stored after processing. Conversation history MUST be reconstructed in strict chronological order.

**Non-Negotiable Rules**:
- Conversation resumption after server restart is a hard requirement
- Message ordering MUST be deterministic and based on timestamps
- Conversation context MUST be available to the AI for every request
- Stored messages MUST include metadata (timestamps, tool invocations, user_id)

**Rationale**: Conversation persistence enables context continuity, debugging, and audit capabilities. Users expect seamless conversation resumption regardless of system state.

## API Contract

The chat API MUST expose a single endpoint for conversational interaction.

**Endpoint Requirements**:
- The endpoint MUST accept user messages and conversation context
- The endpoint MUST return:
  - Assistant response (natural language)
  - Conversation identifier
  - List of MCP tool invocations (with inputs and outputs)
- The API MUST NOT embed business logic outside tool execution
- All task mutations MUST flow through MCP tool calls

**Response Structure**:
```
{
  "response": "<assistant message>",
  "conversation_id": "<uuid>",
  "tool_calls": [
    {
      "tool": "<tool_name>",
      "inputs": {...},
      "outputs": {...}
    }
  ]
}
```

## Natural Language Expectations

The system MUST correctly handle:

1. **Task Operations via Natural Language**:
   - Task creation (e.g., "Add buy groceries to my list")
   - Task listing (e.g., "Show me my tasks", "What's on my list?")
   - Task updating (e.g., "Change the deadline to Friday")
   - Task completion (e.g., "Mark the report as done")
   - Task deletion (e.g., "Remove the dentist appointment")

2. **Implicit References**:
   - "the last task" → most recently created/mentioned task
   - "the meeting task" → task with "meeting" in title
   - "that one" → contextually referenced task

3. **Multi-Step Requests** (best effort):
   - "Add groceries and mark laundry as done" → two tool calls

4. **Confirmations**:
   - All successful actions MUST receive friendly confirmations
   - Confirmations MUST reference what was actually done

## Error Handling Rules

**Non-Negotiable Rules**:
- Errors MUST be user-friendly and non-technical
- Raw system or stack errors MUST NEVER be exposed to users
- Ambiguous destructive requests MUST require clarification before execution
- Failed actions MUST NOT partially modify state (atomic operations)

**Error Response Guidelines**:
- Use natural language to explain what went wrong
- Suggest corrective actions when possible
- Log technical details server-side for debugging
- Never expose database errors, stack traces, or internal paths

## Agent Rules & Restrictions

| Agent | Rules / Restrictions |
|-------|---------------------|
| **Spec Analyst** | Only review and clarify specifications; CANNOT write code or implement features |
| **Backend** | MUST enforce JWT; MUST expose single chat endpoint; CANNOT implement business logic outside MCP tools |
| **Frontend** | MUST be passive interaction layer; CANNOT interpret intent or call task operations directly |
| **AI/MCP Orchestrator** | Interprets user intent; invokes MCP tools; CANNOT access database directly |
| **MCP Tools** | Execute task mutations; MUST validate user ownership; MUST be stateless and deterministic |
| **Database** | Define schemas & indexes; ensure conversation/task persistence; CANNOT implement business logic |
| **QA** | Test all features & report violations; CANNOT modify implementation code |

**Enforcement**: Any violation of these boundaries must be flagged during code review. Agents found violating their boundaries must have their changes reverted and reimplemented correctly.

## Security Constitution

1. **JWT Configuration**: JWT tokens issued via Better Auth with shared secret `BETTER_AUTH_SECRET`
2. **Request Authentication**: Every request MUST include token in `Authorization: Bearer <token>` header
3. **Token Validation**: Token validation is MANDATORY in backend middleware before processing any request
4. **User Filtering**: All operations MUST be filtered by authenticated `user_id` from JWT payload
5. **MCP Tool Security**: Every MCP tool MUST validate `user_id` ownership before executing mutations
6. **Error Responses**:
   - Unauthorized requests → HTTP 401 (no token or invalid token)
   - Forbidden requests → HTTP 403 (valid token, insufficient permissions)
7. **Logging Security**: Logs CANNOT store sensitive information (passwords, JWTs, emails in plain text)

**Security Review**: All API endpoints must pass security review before deployment. Any endpoint that bypasses JWT validation must be explicitly documented and justified.

## Database Rules

1. **Tasks Table Schema**: MUST have `id`, `user_id`, `title`, `description`, `completed`, `created_at`, `updated_at`
2. **Conversations Table Schema**: MUST have `id`, `user_id`, `created_at`, `updated_at`
3. **Messages Table Schema**: MUST have `id`, `conversation_id`, `role` (user/assistant), `content`, `tool_calls` (JSON), `created_at`
4. **Indexing**: MUST have indexes on `user_id`, `conversation_id`, and `created_at` for efficient queries
5. **Foreign Keys**: Enforce referential integrity between users, tasks, conversations, and messages
6. **Access Pattern**: NO direct frontend database access; all queries go through backend API and MCP tools
7. **Schema Compliance**: Database schema MUST match `/specs/database/schema.md` exactly

**Performance Requirements**: All queries must execute in <50ms at p95. Conversation reconstruction must be efficient for histories up to 1000 messages.

## Observability Requirements

**Non-Negotiable Rules**:
- Each request MUST produce traceable tool invocation metadata
- System behavior MUST be debuggable through stored records alone
- All MCP tool calls MUST be logged with inputs, outputs, and timing
- Conversation flow MUST be reconstructible from database records

**Logging Requirements**:
- Log request ID, user ID, timestamp for every request
- Log tool name, inputs (sanitized), outputs, duration for every tool call
- Log errors with correlation IDs for debugging
- Never log sensitive data (tokens, passwords, PII)

## Workflow Constitution

The development workflow MUST follow this sequence:

1. **Write/Update Spec** → `@specs/features/*.md`
2. **Spec Analyst Validates** → Confirms clarity & completeness
3. **Database Agent Designs Schema** → Conversations, messages, tasks tables
4. **Backend Agent Implements API** → Single chat endpoint with JWT
5. **MCP Tools Agent Implements Tools** → All task mutation operations
6. **AI Orchestrator Integration** → Natural language to tool mapping
7. **Frontend Agent Implements UI** → Chat interface with conversation display
8. **QA Agent Validates Everything** → Reports issues with references to specifications
9. **Iteration** → If issues found, specs updated if needed, repeat process

**Gate Enforcement**: No phase can begin until the previous phase passes validation. The QA agent acts as the gatekeeper for phase transitions.

## Documentation & Reference Rules

1. All agents MUST reference specifications using `@specs/...` notation
2. Any deviation from specification MUST be documented in an Architecture Decision Record (ADR) and approved
3. `CLAUDE.md` in root, frontend, and backend MUST guide agent usage
4. Each agent output MUST be self-contained, testable, and spec-compliant
5. All API contracts MUST be documented in `/specs/contracts/` before implementation
6. MCP tool interfaces MUST be documented with input/output schemas

**Documentation Standard**: All public APIs must have OpenAPI/Swagger documentation. All database schemas must have ER diagrams. All architectural decisions must have ADRs.

## Acceptance Rules

Before any feature is marked complete, ALL of the following MUST be true:

- ✅ All endpoints pass JWT validation and filtering by authenticated user
- ✅ All task mutations occur exclusively through MCP tools
- ✅ Conversation context persists across server restarts
- ✅ Natural language commands correctly invoke appropriate tools
- ✅ Error messages are user-friendly and non-technical
- ✅ Frontend is passive and does not interpret user intent
- ✅ Tool invocation metadata is logged for observability
- ✅ QA reports are clear, actionable, and reference specific acceptance criteria
- ✅ Agents have NOT skipped steps in the workflow
- ✅ All tests pass (unit, integration, and contract tests where applicable)
- ✅ Code review completed by at least one other agent/developer
- ✅ Documentation updated to reflect changes

**Definition of Done**: A feature is done when it meets all acceptance criteria, passes all tests, has been deployed to staging, and has been validated by the QA agent against the original specification.

## Success Criteria

Phase III is complete when:

1. ✅ Todos are fully manageable via natural language conversation
2. ✅ Conversation context persists across server restarts
3. ✅ The system scales horizontally without behavior changes
4. ✅ All task state changes occur exclusively through MCP tools
5. ✅ User isolation is enforced at all layers
6. ✅ Error handling provides friendly, non-technical messages
7. ✅ Tool invocations are fully traceable and auditable

## Governance

### Amendment Procedure

1. Proposed amendments MUST be documented in an ADR
2. Amendments require approval from project maintainers
3. Approved amendments MUST include a migration plan for existing code
4. Constitution version MUST be incremented following semantic versioning:
   - **MAJOR**: Backward-incompatible governance/principle removals or redefinitions
   - **MINOR**: New principle/section added or materially expanded guidance
   - **PATCH**: Clarifications, wording improvements, typo fixes

### Compliance Review

- All pull requests and code reviews MUST verify compliance with this constitution
- Complexity that violates principles MUST be explicitly justified in the plan.md file
- The Spec Analyst agent is responsible for constitution compliance enforcement

### Versioning Policy

- Constitution changes require version bump and ratification date update
- All agents must reference the constitution version they comply with
- Breaking changes require a deprecation period of at least one sprint cycle

### Authority Hierarchy

1. **Constitution** (this document) supersedes all other practices
2. **Specifications** in `/specs/` define feature requirements
3. **Templates** in `.specify/templates/` provide structure
4. **Agent-specific guidance** in `CLAUDE.md` files provide runtime context

When conflicts arise, the higher-level document takes precedence.

**Version**: 2.0.0 | **Ratified**: 2026-01-11 | **Last Amended**: 2026-02-07
