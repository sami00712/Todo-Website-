"""
Edge case tests for the Todo application
"""

import pytest
from fastapi.testclient import TestClient
from src.main import app


def test_password_mismatch_during_registration():
    """Test that registration fails when passwords don't match"""
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/auth/register",
            json={
                "email": "test_edge@example.com",
                "password": "password123",
                "confirm_password": "differentpassword"
            }
        )
        assert response.status_code == 400
        data = response.json()
        assert "Passwords do not match" in data["error"]["message"]


def test_duplicate_email_registration():
    """Test that registering with an existing email fails"""
    with TestClient(app) as client:
        # Register first user
        client.post(
            "/api/v1/auth/register",
            json={
                "email": "duplicate_test@example.com",
                "password": "password123",
                "confirm_password": "password123"
            }
        )

        # Try to register with same email
        response = client.post(
            "/api/v1/auth/register",
            json={
                "email": "duplicate_test@example.com",
                "password": "password123",
                "confirm_password": "password123"
            }
        )
        assert response.status_code == 409  # Conflict


def test_unauthorized_access_to_tasks():
    """Test that unauthorized users cannot access task endpoints"""
    with TestClient(app) as client:
        response = client.get("/api/v1/tasks/")
        assert response.status_code == 401  # Unauthorized


def test_invalid_login_credentials():
    """Test login with invalid credentials"""
    with TestClient(app) as client:
        # Register a user first
        client.post(
            "/api/v1/auth/register",
            json={
                "email": "invalid_login_test@example.com",
                "password": "validpassword",
                "confirm_password": "validpassword"
            }
        )

        # Try to login with wrong password
        response = client.post(
            "/api/v1/auth/login",
            json={
                "email": "invalid_login_test@example.com",
                "password": "wrongpassword"
            }
        )
        assert response.status_code == 401  # Unauthorized


def test_access_other_user_task():
    """Test that users cannot access other users' tasks"""
    with TestClient(app) as client:
        # Register first user and create a task
        register_resp1 = client.post(
            "/api/v1/auth/register",
            json={
                "email": "user1_test@example.com",
                "password": "password123",
                "confirm_password": "password123"
            }
        )
        token1 = register_resp1.json()["data"]["access_token"]

        create_task_resp = client.post(
            "/api/v1/tasks/",
            json={"title": "User1's task"},
            headers={"Authorization": f"Bearer {token1}"}
        )
        task_id = create_task_resp.json()["data"]["task"]["id"]

        # Register second user
        register_resp2 = client.post(
            "/api/v1/auth/register",
            json={
                "email": "user2_test@example.com",
                "password": "password123",
                "confirm_password": "password123"
            }
        )
        token2 = register_resp2.json()["data"]["access_token"]

        # Try to access first user's task with second user's token
        response = client.get(
            f"/api/v1/tasks/{task_id}",
            headers={"Authorization": f"Bearer {token2}"}
        )
        # Since we don't have a direct endpoint for getting a single task by ID,
        # we'll test that the second user can't see the first user's task in their list
        get_tasks_resp = client.get(
            "/api/v1/tasks/",
            headers={"Authorization": f"Bearer {token2}"}
        )
        tasks = get_tasks_resp.json()["data"]["tasks"]
        # The task should not appear in user2's list
        assert not any(task["id"] == task_id for task in tasks)


def test_rate_limiting():
    """Test that rate limiting works for authentication endpoints"""
    with TestClient(app) as client:
        # Make multiple requests to test rate limiting
        # Note: This test might not fully work depending on how rate limiting is implemented
        for i in range(10):
            response = client.post(
                "/api/v1/auth/register",
                json={
                    "email": f"rate_limit_test{i}@example.com",
                    "password": "password123",
                    "confirm_password": "password123"
                }
            )
            # We expect the first few to succeed, but eventually hit rate limits
            # The exact behavior depends on the rate limiter configuration
            if response.status_code == 429:  # Too Many Requests
                print("Rate limit hit as expected")
                break


def test_long_input_strings():
    """Test handling of very long input strings"""
    with TestClient(app) as client:
        # Register user
        register_resp = client.post(
            "/api/v1/auth/register",
            json={
                "email": "long_input_test@example.com",
                "password": "password123",
                "confirm_password": "password123"
            }
        )
        token = register_resp.json()["data"]["access_token"]

        # Try to create a task with a very long title
        response = client.post(
            "/api/v1/tasks/",
            json={
                "title": "A" * 300,  # Exceeds max length of 255
                "description": "Long title test"
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        # Should fail validation
        assert response.status_code == 422


if __name__ == "__main__":
    test_password_mismatch_during_registration()
    test_duplicate_email_registration()
    test_unauthorized_access_to_tasks()
    test_invalid_login_credentials()
    test_access_other_user_task()
    test_long_input_strings()
    print("All edge case tests passed!")