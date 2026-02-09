from sqlmodel import Session, select
from fastapi import HTTPException, status
from typing import Optional
from datetime import timedelta
from ..models.user import User, UserCreate, UserRead
from ..core.security import get_password_hash, create_access_token
from ..core.config import settings


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def create_user(self, user_create: UserCreate) -> UserRead:
        """
        Create a new user with hashed password
        """
        # Check if user already exists
        existing_user = self.db.exec(
            select(User).where(User.email == user_create.email)
        ).first()

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User with this email already exists"
            )

        # Hash the password
        hashed_password = get_password_hash(user_create.password)

        # Create the user
        user = User(
            email=user_create.email,
            hashed_password=hashed_password
        )

        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)

        return UserRead(
            id=user.id,
            email=user.email,
            created_at=user.created_at,
            updated_at=user.updated_at
        )

    def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """
        Authenticate user by email and password
        """
        user = self.db.exec(
            select(User).where(User.email == email)
        ).first()

        if not user or not self.verify_password(password, user.hashed_password):
            return None

        return user

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """
        Verify password using the security module
        """
        from ..core.security import verify_password
        return verify_password(plain_password, hashed_password)

    def create_access_token_for_user(self, user: User) -> str:
        """
        Create an access token for the authenticated user
        """
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": str(user.id)}, expires_delta=access_token_expires
        )
        return access_token