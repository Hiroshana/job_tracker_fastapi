from typing import Annotated
import uuid

from fastapi import Depends, HTTPException, APIRouter, status
from fastapi.security import OAuth2PasswordBearer
from app.schemas.user import UserCreate, UserOut
from app.core.security import decode_token
from app.db.session import get_db
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User

router = APIRouter(prefix="/users", tags=["users"])

# This is the OAuth2 scheme used for token authentication. It specifies that the token will be sent in the "Authorization" header as a Bearer token.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


@router.get("/me", response_model=UserOut, status_code=status.HTTP_200_OK)
async def get_my_profile(token: Annotated[str, Depends(oauth2_scheme)], db: Annotated[AsyncSession, Depends(get_db)]):
    """
    get user in the database.
    """

    print("my profile")

    user_id = decode_token(
        token, "access"
    )  # In a real application, you would decode the token to get the user ID. Here, we are just using the token as the user ID for demonstration purposes.

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    # In a real application, you would fetch the user from the database using the user_id.
    user = await db.get(User, uuid.UUID(user_id))  # Fetch the user from the database using the user_id
    return user  # Return the user object, which will be serialized to JSON and sent in the response
    
