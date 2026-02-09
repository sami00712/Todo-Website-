#!/usr/bin/env python3
"""
Direct test of the authentication and task service without API endpoints
"""

from sqlmodel import Session
from uuid import UUID
from src.core.security import get_current_user
from src.services.task_service import TaskService
from src.core.config import engine
from fastapi.security import HTTPAuthorizationCredentials

def test_direct():
    print("Testing direct service calls...")

    # Simulate a valid token payload (decoded)
    # This simulates what would be extracted from a valid JWT
    fake_user_id = UUID("767b8809-0bca-4fb7-8bf5-f953fd16205c")

    # Test the database session directly
    with Session(engine) as session:
        print("Testing task service directly...")

        # Create task service
        task_service = TaskService(session)

        # Test getting tasks for user (this is what's hanging)
        try:
            print("About to call get_tasks_by_user...")
            tasks = task_service.get_tasks_by_user(fake_user_id)
            print(f"Retrieved {len(tasks)} tasks for user")

            # Try with filters
            tasks_completed = task_service.get_tasks_by_user(fake_user_id, completed=True)
            print(f"Retrieved {len(tasks_completed)} completed tasks for user")

            tasks_pending = task_service.get_tasks_by_user(fake_user_id, completed=False)
            print(f"Retrieved {len(tasks_pending)} pending tasks for user")

        except Exception as e:
            print(f"Error in get_tasks_by_user: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    test_direct()