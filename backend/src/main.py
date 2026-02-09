from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from .api.auth_router import router as auth_router
from .api.task_router import router as task_router
from .api.chat_router import router as chat_router
from .core.config import settings
from .core.error_handlers import (
    http_exception_handler,
    validation_exception_handler,
    general_exception_handler
)
from .core.security_middleware import SecurityHeadersMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi import HTTPException

def create_app() -> FastAPI:
    app = FastAPI(
        title="Todo API",
        description="API for the Todo Full-Stack Web Application",
        version="1.0.0",
        openapi_url="/api/openapi.json",
        docs_url="/api/docs",
        redoc_url="/api/redoc"
    )

    # Add error handlers
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)

    # Add security middleware
    app.add_middleware(SecurityHeadersMiddleware)

    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # In production, specify your frontend domain
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    app.include_router(auth_router, prefix="/api/v1")
    app.include_router(task_router, prefix="/api/v1")
    app.include_router(chat_router, prefix="/api/v1")

    @app.get("/")
    def read_root():
        return {"message": "Todo API is running!"}

    @app.get("/health")
    def health_check():
        return {"status": "healthy", "service": "todo-api"}

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)