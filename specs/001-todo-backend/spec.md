---
title: Todo Management Backend
feature: todo-backend
created: 2026-01-18
version: 1.0
---

# Todo Management Backend

## Description

Users can securely create, read, update, and delete their personal todos. Each user sees only their own todos. New users can sign up with email/password, log in/out, and view their profile. Todos include title, description, completion status, and auto-timestamps. Backend integrates with existing frontend for seamless user experience.

## User Scenarios & Testing

### Primary Flows
1. **New user signup**: Enter email/password → Account created → Auto-logged in → Redirect to dashboard with empty todo list.
2. **Existing user login**: Enter email/password → Authenticated → See personal todos.
3. **View todos**: Logged in → Dashboard shows user's todos (title, desc, status).
4. **Create todo**: Enter title/desc → Todo added to list → Timestamps set.
5. **Update todo**: Select todo → Toggle complete/edit title/desc → Changes saved.
6. **Delete todo**: Select todo → Confirm → Todo removed from list.
7. **Logout**: Click logout → Session ends → Redirect to login.

### Edge Cases
- Invalid login/signup (duplicate email, weak password) → Error message.
- Empty title on create → Validation error.
- Non-existent todo access → 404 error.
- Unauthorized access → 401 redirect to login.
- Network failure → Retry with user-friendly message.

## Functional Requirements

1. **User Authentication**
   - Users register with unique email and password.
   - Passwords hashed securely.
   - Sessions/tokens persist across browser closes.
   - Profile shows email.

2. **Todo CRUD (per-user)**
   - List all user's todos, sorted by created_at desc.
   - Create: title (req, 1-255 chars), desc (opt), completed=false.
   - Read one: by ID, owned by user.
   - Update: title, desc, completed.
   - Delete: by ID, owned by user (hard delete).

3. **Validation**
   - Title: required, non-empty, max 255 chars.
   - Desc: max 1000 chars.
   - Email: valid format, unique.

4. **Data Integrity**
   - Todos belong to one user.
   - Auto-set created_at/updated_at on create/update.
   - No cross-user data access.

5. **Error Handling**
   - 401: Unauthorized → login prompt.
   - 404: Todo not found → "Todo not found".
   - 400: Validation fail → field errors.
   - 500: Server error → generic message, log details.

## Success Criteria

- Users sign up/login in <5 seconds (95% cases).
- CRUD operations complete in <2 seconds.
- 100% user data isolation (no cross-user leaks).
- Zero auth bypasses in security tests.
- Frontend integration: all flows work end-to-end without changes.
- Supports 100 concurrent users without degradation.

## Key Entities

- **User**
  - id: UUID primary key
  - email: unique string
  - password_hash: string
  - created_at: timestamp

- **Todo**
  - id: UUID primary key
  - user_id: foreign key to User
  - title: string (1-255)
  - description: text (opt)
  - completed: boolean default false
  - created_at: timestamp default now
  - updated_at: timestamp default now

## Assumptions

- Email/password auth sufficient (no social login).
- Hard delete for todos (soft-delete optional, default off).
- Todos private per user.
- Frontend handles tokens in cookies/headers.
- Standard web perf targets apply.

## Out of Scope

- Sharing todos between users.
- Advanced search/filter.
- File attachments.
- Mobile push notifications.
