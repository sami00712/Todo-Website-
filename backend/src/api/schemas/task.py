from pydantic import BaseModel
from typing import List, Optional
from uuid import UUID
from datetime import datetime


class TaskCreateRequest(BaseModel):
    title: str
    description: Optional[str] = None

    class Config:
        from_attributes = True


class TaskUpdateRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None

    class Config:
        from_attributes = True


class TaskResponse(BaseModel):
    id: int
    user_id: UUID
    title: str
    description: Optional[str]
    completed: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TaskListResponse(BaseModel):
    tasks: List[TaskResponse]
    total: int
    limit: Optional[int] = None
    offset: Optional[int] = None