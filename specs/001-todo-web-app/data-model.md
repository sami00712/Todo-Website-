# Data Model: Phase II – Todo Full-Stack Web Application

**Feature**: `001-todo-web-app` | **Date**: 2026-01-09 | **Spec**: [specs/001-todo-web-app/spec.md](specs/001-todo-web-app/spec.md)

## Entity: User

**Description**: Represents an authenticated individual with unique credentials and permissions to access only their own data.

**Fields**:
- `id` (UUID/String): Unique identifier for the user (Primary Key)
- `email` (String): User's email address (Unique, Required)
- `hashed_password` (String): Securely hashed password (Required)
- `created_at` (DateTime): Timestamp of user creation
- `updated_at` (DateTime): Timestamp of last update

**Relationships**:
- One-to-Many: User → Tasks (via user_id foreign key)

**Validation Rules**:
- Email must be a valid email format
- Email must be unique across all users
- Password must meet minimum security requirements when set

## Entity: Task

**Description**: Represents a unit of work created by a specific user, containing title, description, completion status, and timestamps.

**Fields**:
- `id` (UUID/Integer): Unique identifier for the task (Primary Key)
- `user_id` (UUID/String): Foreign key referencing the owning user (Required, Indexed)
- `title` (String): Task title (Required, Max length: 255)
- `description` (String): Optional task description (Max length: 1000)
- `completed` (Boolean): Completion status (Default: false)
- `created_at` (DateTime): Timestamp of task creation
- `updated_at` (DateTime): Timestamp of last update

**Relationships**:
- Many-to-One: Task → User (via user_id foreign key)

**Validation Rules**:
- Title is required and cannot be empty
- User_id must reference an existing user
- Only the owning user can modify the task

## Database Schema (PostgreSQL)

```sql
-- Users table (managed by Better Auth)
CREATE TABLE users (
    id UUID PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Tasks table
CREATE TABLE tasks (
    id SERIAL PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    completed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Index for efficient user-based queries
CREATE INDEX idx_tasks_user_id ON tasks(user_id);

-- Update trigger for updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_tasks_updated_at BEFORE UPDATE ON tasks FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
```

## API Data Contracts

### Task Creation Request
```json
{
  "title": "string (required, max 255 chars)",
  "description": "string (optional, max 1000 chars)"
}
```

### Task Response
```json
{
  "id": "integer",
  "user_id": "UUID",
  "title": "string",
  "description": "string",
  "completed": "boolean",
  "created_at": "ISO 8601 datetime",
  "updated_at": "ISO 8601 datetime"
}
```

### Task Update Request
```json
{
  "title": "string (optional)",
  "description": "string (optional)",
  "completed": "boolean (optional)"
}
```

## State Transitions

### Task State Transitions
- New Task: `completed: false` (default)
- Update Task: Can toggle `completed` between true/false
- Delete Task: Task is removed from database

### Authorization Rules
- CREATE: Authenticated user can create tasks for themselves
- READ: Authenticated user can only read their own tasks
- UPDATE: Authenticated user can only update their own tasks
- DELETE: Authenticated user can only delete their own tasks