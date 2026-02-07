"""Authentication endpoints - signup, login, logout, me"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from typing import Annotated
from sqlmodel import Session

from database import get_session
from models import User
from schemas.auth import SignupSchema, TokenResponse, UserResponse
from security import (
    create_access_token,
    create_user,
    authenticate_user,
    get_current_user
)

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/signup", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def signup(
    user_data: SignupSchema,
    session: Annotated[Session, Depends(get_session)]
):
    """Register a new user"""
    user = create_user(session, user_data.email, user_data.password)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    return user


@router.post("/login", response_model=TokenResponse)
def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    session: Annotated[Session, Depends(get_session)]
):
    """Login with email and password, returns JWT token"""
    user = authenticate_user(session, form_data.username, form_data.password)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(data={"sub": str(user.id)})

    return TokenResponse(access_token=access_token, token_type="bearer")


@router.post("/logout")
def logout(
    current_user: Annotated[User, Depends(get_current_user)]
):
    """Logout current user (client should discard token)"""
    # JWT tokens are stateless - logout is handled client-side by discarding token
    # For enhanced security, implement token blacklist with Redis
    return {"message": "Successfully logged out"}


@router.get("/me", response_model=UserResponse)
def get_me(
    current_user: Annotated[User, Depends(get_current_user)]
):
    """Get current authenticated user's profile"""
    return current_user
