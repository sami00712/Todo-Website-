import requests
import json

# Test the full task completion flow
BASE_URL = "http://localhost:8000"

def test_task_completion_flow():
    print("Testing task completion flow...")

    # Login to get token
    login_data = {
        "email": "testuser@example.com",
        "password": "testpassword123"
    }
    response = requests.post(
        f"{BASE_URL}/api/v1/auth/login",
        headers={"Content-Type": "application/json"},
        json=login_data
    )

    if response.status_code != 200:
        print(f"Login failed: {response.status_code} - {response.json()}")
        return

    token = response.json()['access_token']
    print(f"Got token: {token[:20]}...")

    # Get existing tasks
    response = requests.get(
        f"{BASE_URL}/api/v1/tasks/",
        headers={"Authorization": f"Bearer {token}"}
    )

    if response.status_code != 200:
        print(f"Get tasks failed: {response.status_code} - {response.json()}")
        return

    tasks = response.json()
    print(f"Found {len(tasks)} tasks")

    if len(tasks) > 0:
        task_id = tasks[0]['id']
        print(f"Updating task {task_id} to completed=True")

        # Update task to mark as completed
        update_data = {
            "completed": True
        }
        response = requests.put(
            f"{BASE_URL}/api/v1/tasks/{task_id}",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {token}"
            },
            json=update_data
        )

        print(f"Update response: {response.status_code}")
        if response.status_code == 200:
            print(f"Task updated successfully: {response.json()}")
        else:
            print(f"Update failed: {response.status_code} - {response.json()}")

    print("Task completion test completed!")

if __name__ == "__main__":
    test_task_completion_flow()