from datetime import datetime, timedelta
from typing import Optional
import os
from sqlmodel import Session, select
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from passlib.context import CryptContext
from .config import settings
from ..models.user import User
from .config import engine  # Import engine to create session directly


# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Security scheme for API docs
security_scheme = HTTPBearer()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain password against its hash
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    Hash a password
    """
    # Ensure password is not longer than 72 bytes (bcrypt limitation)
    # Truncate if necessary to prevent bcrypt errors
    # Need to truncate at character boundary, not byte boundary
    if len(password.encode('utf-8')) > 72:
        # Truncate to 72 UTF-8 bytes maximum, ensuring character boundaries
        encoded = password.encode('utf-8')
        if len(encoded) > 72:
            # Find the largest substring that fits in 72 bytes
            truncated_bytes = encoded[:72]
            # Decode back, handling any incomplete character sequences
            password = truncated_bytes.decode('utf-8', errors='ignore')

    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """
    Create a JWT access token
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security_scheme)
):
    """
    Get the current user from the JWT token
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            credentials.credentials, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception

        # Convert user_id to UUID - handle both string and UUID formats
        import uuid
        try:
            user_uuid = uuid.UUID(user_id)
        except ValueError:
            # If it's not a valid UUID string, raise exception
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    except ValueError:
        # Handle case where user_id is not a valid UUID
        raise credentials_exception

    # Create a database session to query the user
    from sqlmodel import Session
    from .config import engine
    with Session(engine) as session:
        user = session.exec(select(User).where(User.id == user_uuid)).first()

    if user is None:
        raise credentials_exception
    return user


def get_db_session():
    """
    Get database session
    """
    from .config import engine
    with Session(engine) as session:
        yield session