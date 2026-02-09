import os
from openai import OpenAI


def create_todo_assistant():
    """Create the Todo Assistant in OpenAI"""
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    assistant = client.beta.assistants.create(
        name="Todo Assistant",
        description="An AI assistant that helps manage your todo list",
        model="gpt-4o",  # or gpt-4-turbo
        tools=[
            {
                "type": "function",
                "function": {
                    "name": "add_task",
                    "description": "Add a new task",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "title": {"type": "string", "description": "The title of the task"},
                            "description": {"type": "string", "description": "The description of the task"},
                            "user_id": {"type": "string", "description": "The user ID"}
                        },
                        "required": ["title", "user_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "list_tasks",
                    "description": "List tasks for a user",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {"type": "string", "description": "The user ID"},
                            "completed": {"type": "boolean", "description": "Filter by completion status"}
                        },
                        "required": ["user_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "complete_task",
                    "description": "Complete a task",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task_id": {"type": "integer", "description": "The task ID"},
                            "user_id": {"type": "string", "description": "The user ID"}
                        },
                        "required": ["task_id", "user_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "delete_task",
                    "description": "Delete a task",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task_id": {"type": "integer", "description": "The task ID"},
                            "user_id": {"type": "string", "description": "The user ID"}
                        },
                        "required": ["task_id", "user_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "update_task",
                    "description": "Update a task",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task_id": {"type": "integer", "description": "The task ID"},
                            "user_id": {"type": "string", "description": "The user ID"},
                            "title": {"type": "string", "description": "The new title of the task"},
                            "description": {"type": "string", "description": "The new description of the task"},
                            "completed": {"type": "boolean", "description": "The completion status of the task"}
                        },
                        "required": ["task_id", "user_id"]
                    }
                }
            }
        ]
    )

    print(f"Created assistant with ID: {assistant.id}")
    return assistant.id


if __name__ == "__main__":
    assistant_id = create_todo_assistant()
    print(f"Please set TODO_ASSISTANT_ID={assistant_id} in your environment variables")