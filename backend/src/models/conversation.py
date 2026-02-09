from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime
import uuid
from .user import User
from .task import Task


class ConversationBase(SQLModel):
    title: str = Field(max_length=255)
    user_id: uuid.UUID = Field(foreign_key="user.id")


class Conversation(ConversationBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    title: str = Field(max_length=255)
    user_id: uuid.UUID = Field(foreign_key="user.id")
    created_at: Optional[datetime] = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="conversations")
    messages: List["Message"] = Relationship(back_populates="conversation")


class ConversationCreate(ConversationBase):
    title: str


class ConversationRead(ConversationBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime


class MessageBase(SQLModel):
    role: str = Field(max_length=20)  # 'user', 'assistant', 'system'
    content: str
    conversation_id: uuid.UUID = Field(foreign_key="conversation.id")


class Message(MessageBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    role: str = Field(max_length=20)  # 'user', 'assistant', 'system'
    content: str
    conversation_id: uuid.UUID = Field(foreign_key="conversation.id")
    created_at: Optional[datetime] = Field(default_factory=datetime.utcnow)

    # Relationships
    conversation: Conversation = Relationship(back_populates="messages")


class MessageCreate(MessageBase):
    role: str
    content: str


class MessageRead(MessageBase):
    id: uuid.UUID
    created_at: datetime