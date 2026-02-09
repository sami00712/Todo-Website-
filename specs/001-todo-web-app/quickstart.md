# Quickstart Guide: Phase II – Todo Full-Stack Web Application

**Feature**: `001-todo-web-app` | **Date**: 2026-01-09 | **Spec**: [specs/001-todo-web-app/spec.md](specs/001-todo-web-app/spec.md)

## Prerequisites

- Node.js 18+ (for frontend development)
- Python 3.11+ (for backend development)
- PostgreSQL-compatible database (Neon recommended)
- Git version control
- Package managers: pip (Python), npm/yarn (Node.js)

## Environment Setup

### 1. Clone the repository
```bash
git clone <repository-url>
cd todo-web-app
```

### 2. Backend Setup
```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
# Edit .env with your database and auth configuration
```

### 3. Frontend Setup
```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Set environment variables
cp .env.example .env.local
# Edit .env.local with your backend API URL and auth configuration
```

## Database Configuration

### 1. Set up Neon PostgreSQL
1. Create a Neon account at https://neon.tech/
2. Create a new project
3. Copy the connection string to your `.env` files

### 2. Environment Variables (Backend)
```bash
# .env in backend/
DATABASE_URL="your-neon-postgres-connection-string"
SECRET_KEY="your-super-secret-key-for-jwt-signing"
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### 3. Environment Variables (Frontend)
```bash
# .env.local in frontend/
NEXT_PUBLIC_API_BASE_URL="http://localhost:8000"
NEXT_PUBLIC_BETTER_AUTH_URL="http://localhost:8000"
```

## Running the Application

### 1. Start the Backend
```bash
# From backend/ directory
uvicorn src.main:app --reload --port 8000
```

### 2. Start the Frontend
```bash
# From frontend/ directory
npm run dev
```

### 3. Access the Application
- Frontend: http://localhost:3000
- Backend API docs: http://localhost:8000/docs
- Backend API redoc: http://localhost:8000/redoc

## Development Commands

### Backend Commands
```bash
# Run backend with auto-reload
uvicorn src.main:app --reload

# Run tests
pytest

# Format code
black src/
isort src/

# Check linting
flake8 src/
```

### Frontend Commands
```bash
# Start development server
npm run dev

# Build for production
npm run build

# Run tests
npm run test

# Run linting
npm run lint

# Run type checking
npm run type-check
```

## API Endpoints

### Authentication
- `POST /auth/register` - Register a new user
- `POST /auth/login` - Login and get JWT token
- `POST /auth/logout` - Logout (optional)

### Task Management
- `GET /tasks` - Get all tasks for authenticated user
- `POST /tasks` - Create a new task
- `PUT /tasks/{id}` - Update a task
- `DELETE /tasks/{id}` - Delete a task

## Common Tasks

### Running Database Migrations
```bash
# From backend/ directory
alembic revision --autogenerate -m "migration message"
alembic upgrade head
```

### Seeding Development Data
```bash
# From backend/ directory
python -c "from src.core.seed import seed_dev_data; seed_dev_data()"
```

### Running All Tests
```bash
# Backend tests
cd backend && pytest

# Frontend tests
cd frontend && npm run test
```

## Troubleshooting

### Common Issues
1. **Database Connection Issues**: Verify DATABASE_URL in backend/.env
2. **Authentication Failing**: Check that JWT secret keys match between frontend and backend
3. **CORS Issues**: Verify that frontend URL is in the backend's CORS allowed origins
4. **Port Conflicts**: Ensure ports 3000 (frontend) and 8000 (backend) are available

### Resetting Development Environment
```bash
# Stop all processes (Ctrl+C)

# Clear backend virtual environment
cd backend && rm -rf venv && python -m venv venv && source venv/bin/activate && pip install -r requirements.txt

# Clear frontend node_modules
cd frontend && rm -rf node_modules && npm install
```