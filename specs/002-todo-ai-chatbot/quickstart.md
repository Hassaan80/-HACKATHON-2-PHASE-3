# Quickstart: Phase III Todo AI Chatbot

**Feature**: 002-todo-ai-chatbot
**Date**: 2026-02-07

## Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL (Neon account or local)
- OpenAI API key

## Setup

### 1. Clone and Navigate
```bash
cd hackthon-2-phase-3
git checkout 002-todo-ai-chatbot
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
```

Edit `.env`:
```env
DATABASE_URL=postgresql://user:pass@host/db
SECRET_KEY=your-secret-key
OPENAI_API_KEY=sk-your-openai-key
DEBUG=true
```

Run migrations (if using Alembic):
```bash
alembic upgrade head
```

Or let SQLModel create tables on startup.

### 3. Frontend Setup

```bash
cd ../frontend

# Install dependencies
npm install

# Configure environment
cp .env.example .env.local
```

Edit `.env.local`:
```env
NEXT_PUBLIC_API_URL=http://localhost:8001/api
```

### 4. Start Services

**Terminal 1 - Backend**:
```bash
cd backend
source venv/bin/activate
uvicorn main:app --reload --port 8001
```

**Terminal 2 - Frontend**:
```bash
cd frontend
npm run dev
```

## Verify Installation

### Backend Health Check
```bash
curl http://localhost:8001/api/health
# Expected: {"status": "ok"}
```

### Frontend Access
Open http://localhost:3000

## Test the Chat

1. **Sign up/Sign in** at http://localhost:3000/signin
2. **Navigate to Chat** at http://localhost:3000/chat
3. **Try these commands**:
   - "Add a task called test task"
   - "Show me my tasks"
   - "Mark test task as done"
   - "Delete the test task"

## API Test with cURL

```bash
# Get auth token
TOKEN=$(curl -s -X POST http://localhost:8001/api/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=your@email.com&password=yourpassword" \
  | jq -r '.access_token')

# Send chat message
curl -X POST http://localhost:8001/api/chat \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message": "Add buy groceries to my list"}'
```

## Project Structure

```
hackthon-2-phase-3/
├── backend/
│   ├── main.py              # FastAPI app
│   ├── routers/
│   │   └── chat.py          # Chat endpoint
│   ├── mcp/
│   │   └── tools/           # MCP tools
│   └── services/
│       └── chat_service.py  # AI orchestration
├── frontend/
│   ├── app/
│   │   └── chat/            # Chat page
│   └── components/
│       └── chat/            # Chat components
└── specs/
    └── 002-todo-ai-chatbot/ # This feature
```

## Troubleshooting

### "OPENAI_API_KEY not set"
Ensure `.env` contains valid `OPENAI_API_KEY`

### "Connection refused" on frontend
Check backend is running on port 8001

### "401 Unauthorized"
1. Sign in again to get fresh token
2. Check token is being sent in Authorization header

### "Conversation not found"
Conversation may have been deleted. Start a new one by omitting `conversation_id`

## Next Steps

1. Run `/sp.tasks` to generate implementation tasks
2. Run `/sp.implement` to execute tasks
3. Run tests: `pytest` (backend), `npm test` (frontend)
