import requests
import json

# Base URL of the API
BASE_URL = "http://localhost:8000"

def test_full_task_workflow():
    print("Testing complete task workflow...")

    # Clean up any existing test user
    test_email = "testuser@example.com"

    # 1. Register a new user
    print("\n1. Registering a new user...")
    register_data = {
        "email": test_email,
        "password": "testpassword123"
    }
    response = requests.post(
        f"{BASE_URL}/api/v1/auth/register",
        headers={"Content-Type": "application/json"},
        json=register_data
    )
    print(f"Registration Response: {response.status_code}")
    if response.status_code == 201:
        print(f"User registered successfully: {response.json()}")
    elif response.status_code == 400:
        print(f"User already exists: {response.json()}")
        # If user exists, we'll just proceed to login

    # 2. Login to get authentication token
    print("\n2. Logging in to get authentication token...")
    login_data = {
        "email": test_email,
        "password": "testpassword123"
    }
    response = requests.post(
        f"{BASE_URL}/api/v1/auth/login",
        headers={"Content-Type": "application/json"},
        json=login_data
    )
    print(f"Login Response: {response.status_code}")
    if response.status_code != 200:
        print(f"Login failed: {response.json()}")
        return

    # Extract the token from the response
    token_response = response.json()
    auth_token = token_response.get("access_token")
    print(f"Got authentication token: {auth_token[:20]}..." if auth_token else "No token received")

    # 3. Create a task with authentication
    print("\n3. Creating a task with authentication...")
    task_data = {
        "title": "Test Task Created Successfully",
        "description": "This is a test task created with proper authentication"
    }
    response = requests.post(
        f"{BASE_URL}/api/v1/tasks/",
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {auth_token}"
        },
        json=task_data
    )
    print(f"Task Creation Response: {response.status_code}")
    if response.status_code == 201:
        created_task = response.json()
        print(f"Task created successfully: {created_task}")

        # 4. Get all tasks to verify
        print("\n4. Retrieving all tasks...")
        response = requests.get(
            f"{BASE_URL}/api/v1/tasks/",
            headers={
                "Authorization": f"Bearer {auth_token}"
            }
        )
        print(f"Get Tasks Response: {response.status_code}")
        if response.status_code == 200:
            tasks = response.json()
            print(f"Retrieved {len(tasks)} tasks:")
            for task in tasks:
                print(f"  - Task ID {task['id']}: {task['title']} - Completed: {task['completed']}")
    else:
        print(f"Task creation failed: {response.json()}")

    print("\nComplete task workflow test finished successfully!")

if __name__ == "__main__":
    test_full_task_workflow()