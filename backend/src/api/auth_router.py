from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlmodel import Session
from typing import Dict, Any
from ..models.user import UserCreate, UserRead
from ..services.auth import AuthService
from ..api.schemas.auth import UserRegistrationRequest, UserLoginRequest, UserResponse, Token
from ..core.security import get_password_hash, create_access_token, verify_password
from ..core.config import settings
from ..core.security import get_db_session
from slowapi import Limiter
from slowapi.util import get_remote_address


# Initialize rate limiter for this router
limiter = Limiter(key_func=get_remote_address)


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=Dict[str, Any])
async def register(
    user_registration: UserRegistrationRequest,
    db: Session = Depends(get_db_session)
):
    """
    Register a new user
    """
    # Validate password match
    if not user_registration.validate_password_match():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Passwords do not match"
        )

    # Create user using AuthService
    auth_service = AuthService(db)

    try:
        # Create UserCreate object for the service
        user_create_obj = UserCreate(
            email=user_registration.email,
            password=user_registration.password
        )

        user_read = auth_service.create_user(user_create_obj)

        # Create access token
        user_data = {"sub": str(user_read.id)}
        access_token = create_access_token(data=user_data)

        return {
            "success": True,
            "data": {
                "user": user_read,
                "access_token": access_token,
                "token_type": "bearer"
            }
        }
    except HTTPException:
        # Re-raise HTTP exceptions (like 409 for duplicate email)
        raise
    except HTTPException:
        # Re-raise HTTP exceptions (like 409 for duplicate email)
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred during registration"
        )


@router.post("/login", response_model=Dict[str, Any])
async def login(
    user_login: UserLoginRequest,
    db: Session = Depends(get_db_session)
):
    """
    Login a user and return access token
    """
    auth_service = AuthService(db)

    # Authenticate user
    user = auth_service.authenticate_user(user_login.email, user_login.password)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Create access token
    access_token = auth_service.create_access_token_for_user(user)

    return {
        "success": True,
        "data": {
            "user": UserResponse(
                id=user.id,
                email=user.email,
                created_at=user.created_at,
                updated_at=user.updated_at
            ),
            "access_token": access_token,
            "token_type": "bearer"
        }
    }