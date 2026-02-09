import requests
import json

# Test the Next.js API route that forwards to the backend
BASE_URL = "http://localhost:3000"  # Assuming frontend is on port 3000

def test_frontend_api_routes():
    print("Testing frontend API routes that proxy to backend...")

    # First, let's test if the frontend server is running
    try:
        response = requests.get(f"{BASE_URL}")
        print(f"Frontend server status: {response.status_code}")
    except Exception as e:
        print(f"Frontend server not accessible: {e}")
        print("The issue might be that the frontend server is not running")
        return

    # Login to get a token (through frontend proxy)
    login_data = {
        "email": "testuser@example.com",
        "password": "testpassword123"
    }

    try:
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            headers={"Content-Type": "application/json"},
            json=login_data
        )
        print(f"Frontend login response: {response.status_code}")
        if response.status_code != 200:
            print(f"Login failed through frontend: {response.json()}")
            return

        # Get token from frontend response
        token_data = response.json()
        token = token_data.get('access_token')

        if not token:
            print("No token returned from frontend login")
            return

        print(f"Got token from frontend: {token[:20]}...")

        # Get tasks through frontend
        response = requests.get(
            f"{BASE_URL}/api/tasks",
            headers={"Authorization": f"Bearer {token}"}
        )
        print(f"Get tasks through frontend: {response.status_code}")

        if response.status_code != 200:
            print(f"Get tasks failed: {response.json()}")
            return

        tasks = response.json()
        print(f"Got {len(tasks)} tasks from frontend")

        if len(tasks) > 0:
            task_id = tasks[0]['id']
            print(f"Attempting to update task {task_id} through frontend...")

            # Try to update task (this might be where the 500 error occurs)
            update_data = {"completed": True}
            response = requests.put(
                f"{BASE_URL}/api/tasks/{task_id}",
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {token}"
                },
                json=update_data
            )

            print(f"Task update response: {response.status_code}")
            if response.status_code != 200:
                print(f"Task update failed: {response.json()}")
                print("This is likely where the 500 error occurs!")
            else:
                print(f"Task updated successfully through frontend: {response.json()}")

    except Exception as e:
        print(f"Error during frontend API test: {e}")
        print("This confirms there's an issue with the frontend proxy routes")

if __name__ == "__main__":
    test_frontend_api_routes()