import asyncio
from typing import Dict, Any, List
from sqlmodel import Session, select
from ..models.task import Task, TaskUpdate
from ..models.conversation import Message
from ..database.session import get_session
from uuid import UUID
import json
import logging

logger = logging.getLogger(__name__)


async def handle_add_task(context: Dict[str, Any] = None, title: str = None, description: str = None, user_id: str = None) -> Dict[str, Any]:
    """Add a new task for the user"""
    try:
        if not user_id:
            return {"success": False, "error": {"code": "MISSING_USER_ID", "message": "user_id is required"}}

        user_uuid = UUID(user_id)

        with next(get_session()) as db:
            task = Task(
                title=title,
                description=description,
                completed=False,
                user_id=user_uuid
            )
            db.add(task)
            db.commit()
            db.refresh(task)

            return {
                "success": True,
                "task": {
                    "id": task.id,
                    "title": task.title,
                    "description": task.description,
                    "completed": task.completed
                }
            }
    except Exception as e:
        logger.error(f"Error adding task: {str(e)}")
        return {"success": False, "error": {"code": "ADD_TASK_ERROR", "message": str(e)}}


async def handle_list_tasks(context: Dict[str, Any] = None, user_id: str = None, completed: bool = None) -> Dict[str, Any]:
    """List tasks for the user"""
    try:
        if not user_id:
            return {"success": False, "error": {"code": "MISSING_USER_ID", "message": "user_id is required"}}

        user_uuid = UUID(user_id)

        with next(get_session()) as db:
            query = select(Task).where(Task.user_id == user_uuid)

            if completed is not None:
                query = query.where(Task.completed == completed)

            tasks = db.exec(query).all()

            tasks_data = [
                {
                    "id": task.id,
                    "title": task.title,
                    "description": task.description,
                    "completed": task.completed,
                    "created_at": task.created_at.isoformat() if task.created_at else None
                }
                for task in tasks
            ]

            return {
                "success": True,
                "tasks": tasks_data,
                "count": len(tasks_data)
            }
    except Exception as e:
        logger.error(f"Error listing tasks: {str(e)}")
        return {"success": False, "error": {"code": "LIST_TASKS_ERROR", "message": str(e)}}


async def handle_complete_task(context: Dict[str, Any] = None, task_id: int = None, user_id: str = None) -> Dict[str, Any]:
    """Complete a task for the user"""
    try:
        if not user_id:
            return {"success": False, "error": {"code": "MISSING_USER_ID", "message": "user_id is required"}}

        user_uuid = UUID(user_id)

        with next(get_session()) as db:
            task = db.exec(
                select(Task).where(Task.id == task_id, Task.user_id == user_uuid)
            ).first()

            if not task:
                return {"success": False, "error": {"code": "TASK_NOT_FOUND", "message": f"Task with id {task_id} not found for user"}}

            task.completed = True
            db.add(task)
            db.commit()
            db.refresh(task)

            return {
                "success": True,
                "task": {
                    "id": task.id,
                    "title": task.title,
                    "description": task.description,
                    "completed": task.completed
                }
            }
    except Exception as e:
        logger.error(f"Error completing task: {str(e)}")
        return {"success": False, "error": {"code": "COMPLETE_TASK_ERROR", "message": str(e)}}


async def handle_delete_task(context: Dict[str, Any] = None, task_id: int = None, user_id: str = None) -> Dict[str, Any]:
    """Delete a task for the user"""
    try:
        if not user_id:
            return {"success": False, "error": {"code": "MISSING_USER_ID", "message": "user_id is required"}}

        user_uuid = UUID(user_id)

        with next(get_session()) as db:
            task = db.exec(
                select(Task).where(Task.id == task_id, Task.user_id == user_uuid)
            ).first()

            if not task:
                return {"success": False, "error": {"code": "TASK_NOT_FOUND", "message": f"Task with id {task_id} not found for user"}}

            db.delete(task)
            db.commit()

            return {
                "success": True,
                "message": f"Task with id {task_id} deleted successfully"
            }
    except Exception as e:
        logger.error(f"Error deleting task: {str(e)}")
        return {"success": False, "error": {"code": "DELETE_TASK_ERROR", "message": str(e)}}


async def handle_update_task(context: Dict[str, Any] = None, task_id: int = None, user_id: str = None, title: str = None, description: str = None, completed: bool = None) -> Dict[str, Any]:
    """Update a task for the user"""
    try:
        if not user_id:
            return {"success": False, "error": {"code": "MISSING_USER_ID", "message": "user_id is required"}}

        user_uuid = UUID(user_id)

        with next(get_session()) as db:
            task = db.exec(
                select(Task).where(Task.id == task_id, Task.user_id == user_uuid)
            ).first()

            if not task:
                return {"success": False, "error": {"code": "TASK_NOT_FOUND", "message": f"Task with id {task_id} not found for user"}}

            # Update fields if provided
            if title is not None:
                task.title = title
            if description is not None:
                task.description = description
            if completed is not None:
                task.completed = completed

            db.add(task)
            db.commit()
            db.refresh(task)

            return {
                "success": True,
                "task": {
                    "id": task.id,
                    "title": task.title,
                    "description": task.description,
                    "completed": task.completed
                }
            }
    except Exception as e:
        logger.error(f"Error updating task: {str(e)}")
        return {"success": False, "error": {"code": "UPDATE_TASK_ERROR", "message": str(e)}}


# If we want to support the full MCP server protocol, we would add this:
# from mcp.server import Server
# from mcp.types import CallToolResult
#
# mcp_server = Server("todo-mcp-server")
#
# @mcp_server.tool("add_task")
# async def add_task_mcp(context: Dict[str, Any], title: str, description: str = None, user_id: str = None) -> CallToolResult:
#     result = await handle_add_task(context, title, description, user_id)
#     if result.get("success"):
#         return CallToolResult(content=json.dumps(result))
#     else:
#         return CallToolResult(error=result.get("error"))
#
# # Similar implementations for other tools...