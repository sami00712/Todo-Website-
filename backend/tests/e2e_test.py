"""
End-to-end tests for the Todo application
"""

import pytest
from fastapi.testclient import TestClient
from src.main import app


def test_full_user_flow():
    """
    Test the complete user flow: register, login, create task, update task, delete task
    """
    with TestClient(app) as client:
        # Step 1: Register a new user
        register_response = client.post(
            "/api/v1/auth/register",
            json={
                "email": "e2e_test@example.com",
                "password": "securepassword123",
                "confirm_password": "securepassword123"
            }
        )
        assert register_response.status_code == 200
        register_data = register_response.json()
        assert register_data["success"] is True
        assert "access_token" in register_data["data"]

        token = register_data["data"]["access_token"]

        # Step 2: Create a task
        create_task_response = client.post(
            "/api/v1/tasks/",
            json={
                "title": "E2E Test Task",
                "description": "This is a task created during end-to-end testing"
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        assert create_task_response.status_code == 200
        create_data = create_task_response.json()
        assert create_data["success"] is True
        assert create_data["data"]["task"]["title"] == "E2E Test Task"

        task_id = create_data["data"]["task"]["id"]

        # Step 3: Get the task list to verify the task exists
        get_tasks_response = client.get(
            "/api/v1/tasks/",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert get_tasks_response.status_code == 200
        get_data = get_tasks_response.json()
        assert get_data["success"] is True
        assert len(get_data["data"]["tasks"]) >= 1
        assert any(task["id"] == task_id for task in get_data["data"]["tasks"])

        # Step 4: Update the task
        update_task_response = client.put(
            f"/api/v1/tasks/{task_id}",
            json={
                "title": "Updated E2E Test Task",
                "completed": True
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        assert update_task_response.status_code == 200
        update_data = update_task_response.json()
        assert update_data["success"] is True
        assert update_data["data"]["task"]["title"] == "Updated E2E Test Task"
        assert update_data["data"]["task"]["completed"] is True

        # Step 5: Delete the task
        delete_task_response = client.delete(
            f"/api/v1/tasks/{task_id}",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert delete_task_response.status_code == 200
        delete_data = delete_task_response.json()
        assert delete_data["success"] is True
        assert delete_data["message"] == "Task deleted successfully"

        print("✓ Full user flow test passed!")


if __name__ == "__main__":
    test_full_user_flow()
    print("All end-to-end tests passed!")