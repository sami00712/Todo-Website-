# API Contract: Todo Full-Stack Web Application

**Feature**: `001-todo-web-app` | **Date**: 2026-01-09 | **Spec**: [specs/001-todo-web-app/spec.md](specs/001-todo-web-app/spec.md)

## Overview

RESTful API for a multi-user todo application with JWT-based authentication. All endpoints require valid authentication tokens except for authentication endpoints.

## Authentication

All protected endpoints require a valid JWT token in the Authorization header:
```
Authorization: Bearer <jwt-token>
```

## Base URL
```
https://api.todoapp.com/v1  # Production
http://localhost:8000/v1    # Development
```

## Common Response Format

### Success Response
```json
{
  "success": true,
  "data": { ... },
  "message": "Optional success message"
}
```

### Error Response
```json
{
  "success": false,
  "error": {
    "code": "ERROR_CODE",
    "message": "Error message"
  }
}
```

## Endpoints

### Authentication

#### POST /auth/register
Register a new user account.

**Request Body**:
```json
{
  "email": "user@example.com",
  "password": "secure_password_123",
  "confirm_password": "secure_password_123"
}
```

**Success Response** (201 Created):
```json
{
  "success": true,
  "data": {
    "user": {
      "id": "uuid-string",
      "email": "user@example.com",
      "created_at": "2023-01-01T00:00:00Z"
    },
    "access_token": "jwt-token-string",
    "token_type": "bearer"
  }
}
```

**Error Responses**:
- 400: Invalid input data
- 409: User with email already exists

#### POST /auth/login
Authenticate user and return JWT token.

**Request Body**:
```json
{
  "email": "user@example.com",
  "password": "secure_password_123"
}
```

**Success Response** (200 OK):
```json
{
  "success": true,
  "data": {
    "user": {
      "id": "uuid-string",
      "email": "user@example.com"
    },
    "access_token": "jwt-token-string",
    "token_type": "bearer"
  }
}
```

**Error Responses**:
- 400: Invalid input data
- 401: Invalid credentials

#### POST /auth/logout
Logout user (optional endpoint).

**Headers**:
```
Authorization: Bearer <valid-jwt-token>
```

**Success Response** (200 OK):
```json
{
  "success": true,
  "message": "Successfully logged out"
}
```

### Task Management

#### GET /tasks
Retrieve all tasks for the authenticated user.

**Headers**:
```
Authorization: Bearer <valid-jwt-token>
```

**Query Parameters**:
- `completed` (optional): Filter by completion status (true/false)
- `limit` (optional): Number of tasks to return (default: 50, max: 100)
- `offset` (optional): Number of tasks to skip (for pagination)

**Success Response** (200 OK):
```json
{
  "success": true,
  "data": {
    "tasks": [
      {
        "id": 1,
        "user_id": "uuid-string",
        "title": "Complete project",
        "description": "Finish the todo app implementation",
        "completed": false,
        "created_at": "2023-01-01T00:00:00Z",
        "updated_at": "2023-01-01T00:00:00Z"
      }
    ],
    "total": 1,
    "limit": 50,
    "offset": 0
  }
}
```

**Error Responses**:
- 401: Unauthorized (invalid or missing token)

#### POST /tasks
Create a new task for the authenticated user.

**Headers**:
```
Authorization: Bearer <valid-jwt-token>
```

**Request Body**:
```json
{
  "title": "New task title",
  "description": "Optional task description"
}
```

**Validation**:
- `title` is required and must be 1-255 characters
- `description` is optional and must be 0-1000 characters

**Success Response** (201 Created):
```json
{
  "success": true,
  "data": {
    "task": {
      "id": 1,
      "user_id": "uuid-string",
      "title": "New task title",
      "description": "Optional task description",
      "completed": false,
      "created_at": "2023-01-01T00:00:00Z",
      "updated_at": "2023-01-01T00:00:00Z"
    }
  }
}
```

**Error Responses**:
- 400: Invalid input data
- 401: Unauthorized (invalid or missing token)

#### PUT /tasks/{id}
Update an existing task for the authenticated user.

**Path Parameters**:
- `id` (integer): Task ID

**Headers**:
```
Authorization: Bearer <valid-jwt-token>
```

**Request Body** (all fields optional):
```json
{
  "title": "Updated task title",
  "description": "Updated task description",
  "completed": true
}
```

**Success Response** (200 OK):
```json
{
  "success": true,
  "data": {
    "task": {
      "id": 1,
      "user_id": "uuid-string",
      "title": "Updated task title",
      "description": "Updated task description",
      "completed": true,
      "created_at": "2023-01-01T00:00:00Z",
      "updated_at": "2023-01-02T00:00:00Z"
    }
  }
}
```

**Error Responses**:
- 400: Invalid input data
- 401: Unauthorized (invalid or missing token)
- 403: Forbidden (user doesn't own the task)
- 404: Task not found

#### DELETE /tasks/{id}
Delete a task for the authenticated user.

**Path Parameters**:
- `id` (integer): Task ID

**Headers**:
```
Authorization: Bearer <valid-jwt-token>
```

**Success Response** (200 OK):
```json
{
  "success": true,
  "message": "Task deleted successfully"
}
```

**Error Responses**:
- 401: Unauthorized (invalid or missing token)
- 403: Forbidden (user doesn't own the task)
- 404: Task not found

## Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| AUTH_001 | 401 | Invalid or missing authentication token |
| AUTH_002 | 401 | Invalid credentials |
| AUTH_003 | 409 | User already exists |
| TASK_001 | 400 | Invalid task data |
| TASK_002 | 403 | User does not own this task |
| TASK_003 | 404 | Task not found |
| VALIDATION_001 | 400 | Validation error in request data |
| SERVER_001 | 500 | Internal server error |

## Security Requirements

1. All endpoints (except auth) require valid JWT token
2. User data isolation: Users can only access their own tasks
3. Input validation on all requests
4. Proper error handling without information disclosure
5. Rate limiting on authentication endpoints