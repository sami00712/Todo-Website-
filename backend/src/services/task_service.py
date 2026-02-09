from sqlmodel import Session, select
from fastapi import HTTPException, status
from typing import List, Optional
from uuid import UUID
from ..models.task import Task, TaskCreate, TaskRead, TaskUpdate
from ..models.user import User


class TaskService:
    def __init__(self, db: Session):
        self.db = db

    def create_task(self, task_create: TaskCreate, user_id: UUID) -> TaskRead:
        """
        Create a new task for a specific user
        """
        task = Task(
            title=task_create.title,
            description=task_create.description,
            completed=task_create.completed,
            user_id=user_id
        )

        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)

        return TaskRead(
            id=task.id,
            user_id=task.user_id,
            title=task.title,
            description=task.description,
            completed=task.completed,
            created_at=task.created_at,
            updated_at=task.updated_at
        )

    def get_tasks_by_user(self, user_id: UUID, completed: Optional[bool] = None) -> List[TaskRead]:
        """
        Get all tasks for a specific user, optionally filtered by completion status
        """
        query = select(Task).where(Task.user_id == user_id)

        if completed is not None:
            query = query.where(Task.completed == completed)

        tasks = self.db.exec(query).all()

        return [
            TaskRead(
                id=task.id,
                user_id=task.user_id,
                title=task.title,
                description=task.description,
                completed=task.completed,
                created_at=task.created_at,
                updated_at=task.updated_at
            ) for task in tasks
        ]

    def get_task_by_id_and_user(self, task_id: int, user_id: UUID) -> Task:
        """
        Get a specific task by ID and user ID to ensure user owns the task
        """
        task = self.db.exec(
            select(Task).where(Task.id == task_id, Task.user_id == user_id)
        ).first()

        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found or you don't have permission to access it"
            )

        return task

    def update_task(self, task_id: int, task_update: TaskUpdate, user_id: UUID) -> TaskRead:
        """
        Update a task if it belongs to the user
        """
        task = self.get_task_by_id_and_user(task_id, user_id)

        # Update the task with provided values
        update_data = task_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(task, field, value)

        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)

        return TaskRead(
            id=task.id,
            user_id=task.user_id,
            title=task.title,
            description=task.description,
            completed=task.completed,
            created_at=task.created_at,
            updated_at=task.updated_at
        )

    def delete_task(self, task_id: int, user_id: UUID) -> bool:
        """
        Delete a task if it belongs to the user
        """
        task = self.get_task_by_id_and_user(task_id, user_id)

        self.db.delete(task)
        self.db.commit()

        return True