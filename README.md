# Phase II – Todo Full-Stack Web Application

## Overview
A secure, multi-user full-stack todo web application where authenticated users can manage their own tasks with persistent storage. The application follows modern security practices with JWT-based authentication and user data isolation.

## Features
- User authentication and authorization with secure JWT tokens
- Create, read, update, delete tasks with full CRUD functionality
- Secure data isolation ensuring users can only access their own tasks
- Responsive web interface with modern UI/UX design
- Input validation and comprehensive error handling
- Rate limiting and security headers for enhanced protection

## Tech Stack
- Frontend: Next.js 16+, React 19+, TypeScript, Tailwind CSS
- Backend: FastAPI, Python 3.11, SQLModel ORM
- Database: PostgreSQL (Neon-compatible serverless database)
- Authentication: JWT tokens with secure storage and validation
- Testing: pytest (backend), Jest/React Testing Library (frontend)

## Prerequisites
- Node.js 18+ with npm or yarn
- Python 3.11+
- PostgreSQL-compatible database (Neon recommended)
- Git version control

## Setup and Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd todo-web-app
```

2. Setup backend:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

3. Setup frontend:
```bash
cd frontend
npm install
```

4. Configure environment variables (see Environment Configuration below)

## Environment Configuration

Create `.env` files in both backend and frontend directories:

Backend (.env):
```
DATABASE_URL=postgresql://username:password@localhost:5432/todo_db
SECRET_KEY=your-super-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Frontend (.env.local):
```
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
NEXT_PUBLIC_BETTER_AUTH_URL=http://localhost:8000
```

## Running the Application

1. Start the backend:
```bash
cd backend
uvicorn src.main:app --reload --port 8000
```

2. Start the frontend:
```bash
cd frontend
npm run dev
```

3. Access the application:
- Frontend: http://localhost:3000
- Backend API docs: http://localhost:8000/docs
- Backend API redoc: http://localhost:8000/redoc

## API Documentation
The backend provides comprehensive API documentation via FastAPI's built-in documentation at `/docs` and `/redoc` endpoints.

Key endpoints:
- Authentication: `/api/v1/auth/register`, `/api/v1/auth/login`
- Tasks: `/api/v1/tasks/` (GET, POST, PUT, DELETE)

## Architecture
- Monorepo structure with clear separation between frontend and backend
- JWT-based authentication with user data isolation at the database query level
- RESTful API design with consistent error handling and response formatting
- Responsive frontend with protected routes and proper state management
- Clean architecture with separation of concerns (models, services, API layer)

## Security Notes
- All API endpoints require valid JWT authentication tokens
- User data is isolated at the database query level - users can only access their own tasks
- Passwords are securely hashed using bcrypt
- Input validation and sanitization implemented on both frontend and backend
- Security headers configured for production deployment
- Proper error handling without sensitive information disclosure

## Development
- Follow the feature branch workflow
- Write tests for new functionality
- Use type hints and maintain code quality
- Follow the existing code style and patterns
- All changes must pass through the spec-driven development process

## Deployment
1. Build the frontend: `npm run build`
2. Deploy backend with a WSGI/ASGI server (like Gunicorn with uvicorn workers)
3. Configure environment variables for production
4. Set up SSL certificates for secure communication
5. Configure reverse proxy (nginx) for production deployment"# Todo-Website-" 
