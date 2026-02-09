import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session
import uuid
from src.main import app
from src.models.user import User
from src.models.task import Task


def test_create_task(client: TestClient):
    """Test creating a task after user registration and login"""
    # Register and login user first
    register_response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "test@example.com",
            "password": "testpassword",
            "confirm_password": "testpassword"
        }
    )
    assert register_response.status_code == 200
    register_data = register_response.json()
    token = register_data["data"]["access_token"]

    # Create task with auth token
    response = client.post(
        "/api/v1/tasks/",
        json={
            "title": "Test Task",
            "description": "Test Description"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["data"]["task"]["title"] == "Test Task"
    assert data["data"]["task"]["description"] == "Test Description"
    assert data["data"]["task"]["completed"] is False


def test_get_tasks(client: TestClient):
    """Test getting tasks for a user"""
    # Register and login user first
    register_response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "test2@example.com",
            "password": "testpassword",
            "confirm_password": "testpassword"
        }
    )
    assert register_response.status_code == 200
    register_data = register_response.json()
    token = register_data["data"]["access_token"]

    # Create a task
    create_response = client.post(
        "/api/v1/tasks/",
        json={
            "title": "Test Task for Listing",
            "description": "Test Description"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert create_response.status_code == 200

    # Get tasks
    response = client.get(
        "/api/v1/tasks/",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert len(data["data"]["tasks"]) >= 1
    assert data["data"]["tasks"][0]["title"] == "Test Task for Listing"


def test_update_task(client: TestClient):
    """Test updating a task"""
    # Register and login user first
    register_response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "test3@example.com",
            "password": "testpassword",
            "confirm_password": "testpassword"
        }
    )
    assert register_response.status_code == 200
    register_data = register_response.json()
    token = register_data["data"]["access_token"]

    # Create a task
    create_response = client.post(
        "/api/v1/tasks/",
        json={
            "title": "Original Task",
            "description": "Original Description"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert create_response.status_code == 200
    task_id = create_response.json()["data"]["task"]["id"]

    # Update the task
    response = client.put(
        f"/api/v1/tasks/{task_id}",
        json={
            "title": "Updated Task",
            "completed": True
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["data"]["task"]["title"] == "Updated Task"
    assert data["data"]["task"]["completed"] is True


def test_delete_task(client: TestClient):
    """Test deleting a task"""
    # Register and login user first
    register_response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "test4@example.com",
            "password": "testpassword",
            "confirm_password": "testpassword"
        }
    )
    assert register_response.status_code == 200
    register_data = register_response.json()
    token = register_data["data"]["access_token"]

    # Create a task
    create_response = client.post(
        "/api/v1/tasks/",
        json={
            "title": "Task to Delete",
            "description": "Description"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert create_response.status_code == 200
    task_id = create_response.json()["data"]["task"]["id"]

    # Delete the task
    response = client.delete(
        f"/api/v1/tasks/{task_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["message"] == "Task deleted successfully"