# Todo Backend API

FastAPI-based REST API for todo management with JWT authentication.

## Tech Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL (Neon) with SQLModel ORM
- **Auth**: JWT (PyJWT) with bcrypt password hashing
- **Validation**: Pydantic schemas

## Setup

### Prerequisites

- Python 3.9+
- PostgreSQL database (or Neon serverless)

### Installation

```bash
cd backend
pip install -r requirements.txt
```

### Environment Variables

Copy `.env.example` to `.env` and configure:

```env
DATABASE_URL=postgresql://user:password@host:5432/dbname
SECRET_KEY=your-secret-key-change-in-production
DEBUG=false
```

### Run Development Server

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Server runs at `http://localhost:8000`

## API Endpoints

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/signup` | Register new user |
| POST | `/api/auth/login` | Login (OAuth2 form) |
| POST | `/api/auth/logout` | Logout (requires token) |
| GET | `/api/auth/me` | Get current user profile |

### Todos (requires authentication)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/todos` | List todos (paginated) |
| POST | `/api/todos` | Create todo |
| GET | `/api/todos/{id}` | Get todo by ID |
| PUT | `/api/todos/{id}` | Update todo |
| DELETE | `/api/todos/{id}` | Delete todo |

### Health Check

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Server health status |

## API Documentation

Interactive docs available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Authentication Flow

1. **Signup**: POST to `/api/auth/signup` with email and password
2. **Login**: POST to `/api/auth/login` with form data (username=email, password)
3. **Use Token**: Include in `Authorization: Bearer <token>` header
4. **Access Protected Routes**: All `/api/todos` endpoints require valid token

## Request/Response Examples

### Signup
```bash
curl -X POST http://localhost:8000/api/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "secure123"}'
```

### Login
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=secure123"
```

### Create Todo
```bash
curl -X POST http://localhost:8000/api/todos \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"title": "My todo", "description": "Optional description"}'
```

### List Todos
```bash
curl http://localhost:8000/api/todos \
  -H "Authorization: Bearer <token>"
```
