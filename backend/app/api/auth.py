from typing import Annotated
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import Depends, HTTPException, APIRouter, status
from app.schemas.user import UserCreate, UserOut
from app.db.session import get_db
from fastapi.concurrency import run_in_threadpool
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models import User
from app.schemas.token import Token, RefreshRequest, AccessToken
from fastapi.security import OAuth2PasswordRequestForm

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def signup(user_in: UserCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    """
    Create a new user in the database.
    """

    email = user_in.email.lower()  # Normalize the email to lowercase for consistency

    # Look for an existing user with the same email
    existing_user = await db.execute(User.__table__.select().where(User.email == email))
    if existing_user.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email already exists.",
        )

    # Hash the password
    hashed = await run_in_threadpool(hash_password, user_in.password)

    # Create a new user instance
    new_user = User(
        email=email,
        hashed_password=hashed,
        full_name=user_in.full_name,
    )

    # Add the new user to the database
    db.add(new_user)  # Staging the new user instance to the session
    await db.commit()  # Committing the transaction to persist the new user in the database
    await db.refresh(
        new_user
    )  # Refreshing the new user instance to get the updated state from the database

    return new_user


# auth/login endpoint
@router.post("/login", response_model=Token, status_code=status.HTTP_200_OK)
async def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """
    Authenticate a user and return access and refresh tokens.
    """
    email = (
        form_data.username.lower()
    )  # Normalize the email to lowercase for consistency
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    login_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid email or password.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    # if user not exist
    if not user:
        raise login_error

    # If password wrong
    if not await run_in_threadpool(
        verify_password, form_data.password, user.hashed_password
    ):
        raise login_error

    # If email and password are correct
    return Token(
        access_token=create_access_token(str(user.id)),
        refresh_token=create_refresh_token(str(user.id)),
    )


@router.post("/refresh", response_model=AccessToken, status_code=status.HTTP_200_OK)
async def refresh(body: RefreshRequest):
    """
    This function is a placeholder for the refresh token endpoint.
    It should handle the logic for refreshing the access token using the refresh token.
    """
    user_id = decode_token(body.refresh_token, "refresh")

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return AccessToken(access_token=create_access_token(str(user_id)))
