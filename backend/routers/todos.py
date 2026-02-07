"""Todo CRUD endpoints - all user-scoped via JWT"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional, Annotated
from sqlmodel import Session, select, func
import uuid

from database import get_session
from models import Todo, User
from security import get_current_user
from schemas.todo import TodoCreateSchema, TodoUpdateSchema, TodoResponseSchema

router = APIRouter(prefix="/api/todos", tags=["todos"])

@router.get("/", response_model=dict)
def list_todos(
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(50, ge=1, le=100, description="Items per page"),
    completed: Optional[bool] = Query(None, description="Filter by completed status")
):
    """List todos for current user with pagination and optional filter"""
    skip = (page - 1) * limit

    # Build query with user scoping
    query = select(Todo).where(Todo.user_id == current_user.id)

    # Apply completed filter if provided
    if completed is not None:
        query = query.where(Todo.completed == completed)

    # Order by creation time (newest first)
    query = query.order_by(Todo.created_at.desc())

    # Get total count for pagination
    count_query = select(func.count()).select_from(query.subquery())
    total = session.exec(count_query).first()

    # Get paginated results
    query = query.offset(skip).limit(limit)
    todos = session.exec(query).all()

    return {
        "todos": todos,
        "total": total,
        "page": page,
        "limit": limit,
        "pages": (total + limit - 1) // limit if total else 1
    }


@router.post("/", response_model=TodoResponseSchema, status_code=status.HTTP_201_CREATED)
def create_todo(
    todo_data: TodoCreateSchema,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """Create a new todo for current user"""
    todo = Todo(
        **todo_data.dict(),
        user_id=current_user.id
    )
    session.add(todo)
    session.commit()
    session.refresh(todo)
    return todo


@router.get("/{todo_id}", response_model=TodoResponseSchema)
def get_todo(
    todo_id: str,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """Get a specific todo by ID (must belong to current user)"""
    try:
        todo_uuid = uuid.UUID(todo_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid todo ID format"
        )

    todo = session.exec(
        select(Todo).where(Todo.id == todo_uuid, Todo.user_id == current_user.id)
    ).first()

    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found or access denied"
        )

    return todo


@router.put("/{todo_id}", response_model=TodoResponseSchema)
def update_todo(
    todo_id: str,
    todo_data: TodoUpdateSchema,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """Update a todo (must belong to current user)"""
    try:
        todo_uuid = uuid.UUID(todo_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid todo ID format"
        )

    todo = session.exec(
        select(Todo).where(Todo.id == todo_uuid, Todo.user_id == current_user.id)
    ).first()

    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found or access denied"
        )

    # Update only provided fields
    update_data = todo_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(todo, field, value)

    session.add(todo)
    session.commit()
    session.refresh(todo)
    return todo


@router.delete("/{todo_id}", status_code=status.HTTP_200_OK)
def delete_todo(
    todo_id: str,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """Delete a todo (must belong to current user)"""
    try:
        todo_uuid = uuid.UUID(todo_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid todo ID format"
        )

    todo = session.exec(
        select(Todo).where(Todo.id == todo_uuid, Todo.user_id == current_user.id)
    ).first()

    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found or access denied"
        )

    session.delete(todo)
    session.commit()

    return {"message": "Todo deleted successfully"}
