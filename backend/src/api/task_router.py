from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlmodel import Session
from typing import Dict, Any, Optional
from uuid import UUID
from ..models.task import TaskCreate, TaskUpdate
from ..services.task_service import TaskService
from ..api.schemas.task import TaskCreateRequest, TaskUpdateRequest
from ..core.security import get_current_user, get_db_session
from ..models.user import User
from ..models.task import TaskRead  # Import TaskRead to make sure it's available

router = APIRouter(prefix="/tasks", tags=["Tasks"])

@router.post("/", response_model=Dict[str, Any])
async def create_task(
    request: Request,
    task_create: TaskCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    """
    Create a new task for the current user
    """
    task_service = TaskService(db)

    # Create TaskCreate object
    task_create_obj = TaskCreate(
        title=task_create.title,
        description=task_create.description,
        completed=False  # Default to not completed
    )

    task = task_service.create_task(task_create_obj, current_user.id)

    return {
        "success": True,
        "data": {
            "task": task
        }
    }


@router.get("/", response_model=Dict[str, Any])
async def get_tasks(
    request: Request,
    completed: Optional[bool] = Query(None, description="Filter by completion status"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    """
    Get all tasks for the current user
    """
    task_service = TaskService(db)

    tasks = task_service.get_tasks_by_user(current_user.id, completed)

    return {
        "success": True,
        "data": {
            "tasks": tasks,
            "total": len(tasks)
        }
    }


@router.put("/{task_id}", response_model=Dict[str, Any])
async def update_task(
    request: Request,
    task_id: int,
    task_update: TaskUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    """
    Update an existing task for the current user
    """
    task_service = TaskService(db)

    # Create TaskUpdate object
    task_update_obj = TaskUpdate(
        title=task_update.title,
        description=task_update.description,
        completed=task_update.completed
    )

    task = task_service.update_task(task_id, task_update_obj, current_user.id)

    return {
        "success": True,
        "data": {
            "task": task
        }
    }


@router.delete("/{task_id}", response_model=Dict[str, Any])
async def delete_task(
    request: Request,
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    """
    Delete a task for the current user
    """
    task_service = TaskService(db)

    success = task_service.delete_task(task_id, current_user.id)

    if success:
        return {
            "success": True,
            "message": "Task deleted successfully"
        }
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )