from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash
from app.core.config import settings

password_hash = (
    PasswordHash.recommended()
)  # Use the recommended hashing algorithm for password hashing

ALGORITHM = "HS256"  # Algorithm used for JWT encoding and decoding


def hash_password(password: str) -> str:
    """
    Hashes a password using the recommended hashing algorithm.

    Args:
        password (str): The plain text password to be hashed.

    Returns:
        str: The hashed password.
    """
    return password_hash.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verifies a plain text password against a hashed password.

    Args:
        plain_password (str): The plain text password to verify.
        hashed_password (str): The hashed password to compare against.

    Returns:
        bool: True if the passwords match, False otherwise.
    """
    return password_hash.verify(plain_password, hashed_password)


def create_token(subject: str, token_type: str, lifetime: timedelta) -> str:
    """
    Creates a JWT token.

    Args:
        subject (str): The subject of the token (e.g., user ID).
        token_type (str): The type of the token (e.g., "access" or "refresh").
        lifetime (timedelta): The lifetime of the token.

    Returns:
        str: The encoded JWT token.
    """

    expiration_time = datetime.now(timezone.utc) + lifetime

    payload = {"sub": subject, "type": token_type, "exp": expiration_time}

    return jwt.encode(payload, settings.SECRET_KEY, algorithm=ALGORITHM)


def create_access_token(subject: str) -> str:
    """
    Creates a JWT access token.

    Args:
        subject (str): The subject of the token (e.g., user ID).
    Returns:
        str: The encoded JWT access token.
    """
    return create_token(
        subject, "access", timedelta(minutes=settings.access_token_expire_minutes)
    )


def create_refresh_token(subject: str) -> str:
    """
    Creates a JWT refresh token.

    Args:
        subject (str): The subject of the token (e.g., user ID).

    Returns:
        str: The encoded JWT refresh token.
    """
    return create_token(
        subject, "refresh", timedelta(days=settings.refresh_token_expire_days)
    )
    
def decode_token(token: str, expected_type: str) -> str | None:
    """
    Decodes a JWT token and verifies its type.

    Args:
        token (str): The JWT token to decode.
        expected_type (str): The expected type of the token (e.g., "access" or "refresh").

    Returns:
        str: The subject of the token (e.g., user ID).

    Raises:
        jwt.ExpiredSignatureError: If the token has expired.
        jwt.InvalidTokenError: If the token is invalid or does not match the expected type.
    """
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("type") != expected_type:
            raise jwt.InvalidTokenError("Invalid token type")
        return payload.get("sub")
    except jwt.ExpiredSignatureError:
        raise jwt.ExpiredSignatureError("Token has expired")
    except jwt.InvalidTokenError as e:
        raise jwt.InvalidTokenError(f"Invalid token: {str(e)}")
