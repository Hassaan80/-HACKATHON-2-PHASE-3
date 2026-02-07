# Todo Data Model

## Tables
- users: id (uuid PK), email (unique), passwordHash, createdAt
- todos: id (uuid PK), userId (FK), title (varchar), completed (bool), createdAt, updatedAt

## Indexes
- todos_userId_idx
- todos_title_idx (partial)