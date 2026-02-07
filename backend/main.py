"""FastAPI main application for Todo Backend"""

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from database import create_db_and_tables
from routers import auth, todos
from routers import chat


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle events - create DB tables on startup"""
    print("Creating database tables...")
    create_db_and_tables()
    print("Database tables created successfully!")
    yield


app = FastAPI(
    title="Todo Backend API",
    description="Full CRUD Todo App with JWT Authentication",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"},
    )


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "ok", "message": "Todo Backend API is running"}


# Include routers
app.include_router(auth.router)
app.include_router(todos.router)
app.include_router(chat.router)  # Phase III: Chat endpoint
