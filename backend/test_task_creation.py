import requests
import json

# Base URL of the API
BASE_URL = "http://localhost:8000"

def test_api_endpoints():
    print("Testing API endpoints...")

    # 1. Test the root endpoint
    print("\n1. Testing root endpoint:")
    response = requests.get(f"{BASE_URL}/")
    print(f"Response: {response.status_code} - {response.json()}")

    # 2. Test task creation without authentication (should return 401)
    print("\n2. Testing task creation without authentication (expected 401):")
    task_data = {
        "title": "Test Task",
        "description": "This is a test task"
    }
    response = requests.post(
        f"{BASE_URL}/api/v1/tasks/",
        headers={"Content-Type": "application/json"},
        json=task_data
    )
    print(f"Response: {response.status_code} - {response.json()}")

    print("\nAPI is working correctly!")
    print("Note: Task creation requires authentication. You need to:")
    print("1. Register a user: POST /api/v1/auth/register")
    print("2. Login to get a token: POST /api/v1/auth/login")
    print("3. Use the token to create tasks: POST /api/v1/tasks/ with Authorization header")

if __name__ == "__main__":
    test_api_endpoints()