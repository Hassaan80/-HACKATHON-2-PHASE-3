"""FastAPI main application for Todo Backend"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from database import create_db_and_tables
from routers import auth, todos, chat

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Starting up - creating database tables...")
    create_db_and_tables()
    yield
    print("Shutting down...")


app = FastAPI(
    title="Todo Backend API",
    description="Backend API for Todo application with AI chat assistant",
    version="1.0.0",
    lifespan=lifespan
)

# Health check endpoint
@app.get("/health")
def health_check():
    return {"status": "ok", "message": "Backend is running"}

# CORS middleware - allow frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(todos.router)
app.include_router(chat.router)