#!/usr/bin/env python3
"""
Debug script to test database connectivity and queries
"""

from sqlmodel import Session, select
from src.models.user import User
from src.models.task import Task
from src.core.config import engine
from uuid import UUID

def test_database():
    print("Testing database connectivity...")

    try:
        # Test connecting to the database
        with Session(engine) as session:
            print("Connected to database successfully")

            # Test querying users
            users = session.exec(select(User)).all()
            print(f"Found {len(users)} users in database")

            # Test querying tasks
            tasks = session.exec(select(Task)).all()
            print(f"Found {len(tasks)} tasks in database")

            # Test with a specific user ID (using the one from our test)
            try:
                user_id = UUID("767b8809-0bca-4fb7-8bf5-f953fd16205c")
                user_tasks = session.exec(select(Task).where(Task.user_id == user_id)).all()
                print(f"Found {len(user_tasks)} tasks for user {user_id}")
            except Exception as e:
                print(f"Error querying tasks for user: {e}")

    except Exception as e:
        print(f"Database error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_database()