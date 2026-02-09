import requests

# Test the Flask app
base_url = "http://127.0.0.1:8000"

# Test the root endpoint
try:
    response = requests.get(f"{base_url}/")
    print("Root endpoint response:", response.json())
except Exception as e:
    print("Error connecting to root endpoint:", e)

# Test the API endpoint
try:
    response = requests.get(f"{base_url}/api/v1/tasks/")
    print("Tasks endpoint response:", response.json())
except Exception as e:
    print("Error connecting to tasks endpoint:", e)