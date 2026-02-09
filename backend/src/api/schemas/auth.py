from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    user_id: Optional[str] = None


class UserRegistrationRequest(BaseModel):
    email: str
    password: str
    confirm_password: str

    def validate_password_match(self) -> bool:
        """Validate that password and confirm_password match"""
        return self.password == self.confirm_password


class UserLoginRequest(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    id: UUID
    email: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True