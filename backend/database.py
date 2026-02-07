"""Database configuration for Neon Postgres with SQLModel"""

from sqlmodel import create_engine, Session, SQLModel
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL not found in environment variables")

engine = create_engine(DATABASE_URL, echo=True if os.getenv("DEBUG") else False)


def get_session():
    """Dependency for FastAPI routes"""
    with Session(engine) as session:
        yield session


def create_db_and_tables():
    """Create all tables on startup"""
    SQLModel.metadata.create_all(engine)
