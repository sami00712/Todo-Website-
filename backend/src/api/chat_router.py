from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlmodel import Session, select
from typing import Dict, Any, Optional
from uuid import UUID
from ..models.conversation import ConversationRead, MessageCreate
from ..services.todo_agent_service import TodoAgentService
from ..core.security import get_current_user
from ..database.session import get_session
from ..models.user import User
from pydantic import BaseModel


router = APIRouter(prefix="/chat", tags=["Chat"])


class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None


class ChatResponse(BaseModel):
    conversation_id: str
    response: str
    tool_calls: Optional[list] = []


@router.post("/{user_id}", response_model=ChatResponse)
async def chat(
    user_id: str,
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    """
    Chat endpoint for the AI assistant
    """
    # Verify that the user_id in the path matches the authenticated user
    if str(current_user.id) != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this user's chat"
        )

    try:
        agent_service = TodoAgentService()
        result = await agent_service.process_message(
            user_message=request.message,
            user_id=user_id,
            conversation_id=request.conversation_id
        )

        return ChatResponse(
            conversation_id=result["conversation_id"],
            response=result["response"],
            tool_calls=result.get("tool_calls", [])
        )
    except Exception as e:
        # Log the error for debugging
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error processing chat message: {str(e)}")

        # Return a user-friendly error message
        fallback_response = "I'm having trouble processing your request right now. Please try again or rephrase your message."

        # For the fallback, just return a response without storing to DB to avoid further errors
        # Create a mock conversation ID if needed
        import uuid
        conversation_id = request.conversation_id or str(uuid.uuid4())

        return ChatResponse(
            conversation_id=conversation_id,
            response=fallback_response,
            tool_calls=[]
        )


class GetConversationHistoryResponse(BaseModel):
    messages: list


@router.get("/{user_id}/conversations/{conversation_id}")
async def get_conversation_history(
    user_id: str,
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    """
    Get conversation history
    """
    # Verify that the user_id in the path matches the authenticated user
    if str(current_user.id) != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this user's chat"
        )

    try:
        agent_service = TodoAgentService()
        messages = await agent_service.get_conversation_history(conversation_id, user_id)

        return GetConversationHistoryResponse(messages=messages)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving conversation history: {str(e)}"
        )


class ListConversationsResponse(BaseModel):
    conversations: list


@router.get("/{user_id}/conversations")
async def list_user_conversations(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    """
    List all conversations for a user
    """
    # Verify that the user_id in the path matches the authenticated user
    if str(current_user.id) != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this user's chat"
        )

    try:
        from sqlmodel import select
        from ..models.conversation import Conversation

        conversations = db.exec(
            select(Conversation)
            .where(Conversation.user_id == UUID(user_id))
            .order_by(Conversation.created_at.desc())
        ).all()

        return ListConversationsResponse(
            conversations=[
                {
                    "id": str(conv.id),
                    "title": conv.title,
                    "created_at": conv.created_at.isoformat()
                }
                for conv in conversations
            ]
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error listing conversations: {str(e)}"
        )