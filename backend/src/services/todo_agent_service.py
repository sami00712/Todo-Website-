import os
import asyncio
from typing import Dict, Any, List
from ..models.conversation import Message, Conversation
from ..database.session import get_session
from sqlmodel import select
from uuid import UUID
import json
import logging

logger = logging.getLogger(__name__)


class TodoAgentService:
    def __init__(self):
        # Check if OpenAI is available
        openai_available = True
        try:
            from openai import OpenAI
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                logger.warning("OpenAI API key not found. Using fallback implementation.")
                openai_available = False
            else:
                self.client = OpenAI(api_key=api_key)
        except ImportError:
            logger.warning("OpenAI package not found. Using fallback implementation.")
            openai_available = False

        self.openai_available = openai_available
        self.tools = [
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

    def create_assistant(self):
        """Create the Todo Assistant"""
        if not self.openai_available:
            # Return a mock assistant ID when OpenAI is not available
            return type('MockAssistant', (), {'id': 'mock-assistant-id'})()

        return self.client.beta.assistants.create(
            name="Todo Assistant",
            description="An AI assistant that helps manage your todo list",
            model="gpt-4o",  # or gpt-4-turbo
            tools=self.tools
        )

    def create_thread(self):
        """Create a new thread for conversation"""
        if not self.openai_available:
            # Return a mock thread when OpenAI is not available
            return type('MockThread', (), {'id': 'mock-thread-id'})()

        return self.client.beta.threads.create()

    async def process_message(self, user_message: str, user_id: str, conversation_id: str = None):
        """Process a user message and return the assistant response"""
        with next(get_session()) as db:
            # Get or create conversation
            if conversation_id:
                conv_uuid = UUID(conversation_id)
                conversation = db.exec(
                    select(Conversation).where(Conversation.id == conv_uuid)
                ).first()
            else:
                # Create new conversation
                conversation = Conversation(
                    title=user_message[:50] + "..." if len(user_message) > 50 else user_message,
                    user_id=UUID(user_id)
                )
                db.add(conversation)
                db.commit()
                db.refresh(conversation)

            # Store user message
            user_msg = Message(
                role="user",
                content=user_message,
                conversation_id=conversation.id
            )
            db.add(user_msg)
            db.commit()

            # Handle the message based on whether OpenAI is available
            if self.openai_available:
                # Use OpenAI when available
                try:
                    # Create or get thread - In this implementation we'll use session storage
                    # In a real implementation, you'd want to persist the thread_id with the conversation
                    from threading import local
                    thread_storage = local()

                    if not hasattr(thread_storage, 'threads'):
                        thread_storage.threads = {}

                    thread_key = str(conversation.id)
                    if thread_key in thread_storage.threads:
                        thread_id = thread_storage.threads[thread_key]
                    else:
                        thread = self.create_thread()
                        thread_id = thread.id
                        thread_storage.threads[thread_key] = thread_id

                    # Add message to thread
                    self.client.beta.threads.messages.create(
                        thread_id=thread_id,
                        role="user",
                        content=user_message
                    )

                    # Run the assistant
                    run = self.client.beta.threads.runs.create_and_poll(
                        thread_id=thread_id,
                        assistant_id=os.getenv("TODO_ASSISTANT_ID", self.create_assistant().id),  # Create if not exists
                        tools=self.tools
                    )

                    # Process tool calls if any
                    while run.status == 'requires_action':
                        tool_calls = []
                        for tool_call in run.required_action.submit_tool_outputs.tool_calls:
                            function_name = tool_call.function.name
                            function_args = json.loads(tool_call.function.arguments)

                            # Add user_id to function args if not present
                            if 'user_id' not in function_args:
                                function_args['user_id'] = user_id

                            # Execute the tool function based on the name
                            result = await self.execute_tool(function_name, function_args)

                            tool_calls.append({
                                "tool_call_id": tool_call.id,
                                "output": json.dumps(result)
                            })

                        # Submit tool outputs
                        run = self.client.beta.threads.runs.submit_tool_outputs_and_poll(
                            thread_id=thread_id,
                            run_id=run.id,
                            tool_outputs=tool_calls
                        )

                    # Get the final messages
                    thread_messages = self.client.beta.threads.messages.list(thread_id=thread_id)

                    # Get the latest assistant message
                    assistant_response = ""
                    for msg in thread_messages.data:
                        if msg.role == "assistant":
                            assistant_response = msg.content[0].text.value
                            break

                except Exception as e:
                    logger.error(f"Error processing message with OpenAI: {str(e)}")
                    # Fall back to rule-based response
                    assistant_response = self.generate_fallback_response(user_message)
            else:
                # Use rule-based response when OpenAI is not available
                assistant_response = self.generate_fallback_response(user_message)

            # Store assistant message
            if assistant_response:
                assistant_msg = Message(
                    role="assistant",
                    content=assistant_response,
                    conversation_id=conversation.id
                )
                db.add(assistant_msg)
                db.commit()

            return {
                "conversation_id": str(conversation.id),
                "response": assistant_response,
                "tool_calls": []  # This would include actual tool call results in a real implementation
            }

    def generate_fallback_response(self, user_message: str) -> str:
        """Generate a response based on rules when OpenAI is not available"""
        user_message_lower = user_message.lower()

        # Rule-based responses for common commands
        if "add" in user_message_lower or "create" in user_message_lower or "new task" in user_message_lower:
            return "I can help you add a task. Please use the task creation form in the UI or let me know the title and description of the task you'd like to add."
        elif "list" in user_message_lower or "show" in user_message_lower or "view" in user_message_lower or "my tasks" in user_message_lower:
            return "I can help you view your tasks. Please refresh the tasks page in the UI to see your current task list."
        elif "complete" in user_message_lower or "done" in user_message_lower or "finish" in user_message_lower:
            return "I can help you mark a task as complete. Please click the checkbox next to the task in the UI to mark it as done."
        elif "delete" in user_message_lower or "remove" in user_message_lower:
            return "I can help you delete a task. Please use the delete button next to the task in the UI to remove it."
        elif "update" in user_message_lower or "change" in user_message_lower or "modify" in user_message_lower:
            return "I can help you update a task. Please click the edit button next to the task in the UI to modify its details."
        elif "hello" in user_message_lower or "hi " in user_message_lower or "hey" in user_message_lower:
            return "Hello! I'm your Todo Assistant. I can help you manage your tasks. You can ask me to add, list, complete, update, or delete tasks."
        elif "help" in user_message_lower:
            return "I'm here to help you manage your tasks! You can ask me to: \n- Add a new task\n- List your tasks\n- Mark a task as complete\n- Update a task\n- Delete a task\n\nFor now, please use the UI to perform these actions. I'm working on connecting to the backend to enable voice commands."
        else:
            return "I understand you'd like to manage your tasks. You can ask me to add, list, complete, update, or delete tasks. For now, please use the UI to perform these actions. I'm working on connecting to the backend to enable voice commands."

    async def execute_tool(self, function_name: str, function_args: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the requested tool"""
        # This method should connect to the MCP server in a real implementation
        # For now, simulating the execution with direct database access

        from ..mcp.server import handle_add_task, handle_list_tasks, handle_complete_task, handle_delete_task, handle_update_task

        try:
            if function_name == "add_task":
                return await handle_add_task({}, **function_args)
            elif function_name == "list_tasks":
                return await handle_list_tasks({}, **function_args)
            elif function_name == "complete_task":
                return await handle_complete_task({}, **function_args)
            elif function_name == "delete_task":
                return await handle_delete_task({}, **function_args)
            elif function_name == "update_task":
                return await handle_update_task({}, **function_args)
            else:
                return {"success": False, "error": f"Unknown function: {function_name}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def get_conversation_history(self, conversation_id: str, user_id: str):
        """Get conversation history"""
        with next(get_session()) as db:
            conversation = db.exec(
                select(Conversation)
                .where(Conversation.id == UUID(conversation_id), Conversation.user_id == UUID(user_id))
            ).first()

            if not conversation:
                return []

            messages = db.exec(
                select(Message)
                .where(Message.conversation_id == UUID(conversation_id))
                .order_by(Message.created_at)
            ).all()

            return [
                {
                    "role": msg.role,
                    "content": msg.content,
                    "timestamp": msg.created_at.isoformat()
                }
                for msg in messages
            ]