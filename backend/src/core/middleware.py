from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from ..core.security import get_current_user
from ..models.user import User
from typing import Callable, Awaitable
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp


class AuthMiddleware(BaseHTTPMiddleware):
    """
    Middleware to handle authentication for protected routes
    """
    def __init__(self, app: ASGIApp, exempt_paths: list = None):
        super().__init__(app)
        self.exempt_paths = exempt_paths or []

    async def dispatch(self, request: Request, call_next: Callable[[Request], Awaitable]):
        # Check if the path is exempt from authentication
        if request.url.path in self.exempt_paths:
            response = await call_next(request)
            return response

        # Attempt to get the current user
        try:
            # We'll extract the token and validate it
            auth_header = request.headers.get("Authorization")
            if not auth_header or not auth_header.startswith("Bearer "):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Not authenticated",
                    headers={"WWW-Authenticate": "Bearer"}
                )

            # For now, we'll validate the token manually
            # In practice, we'd call get_current_user, but to avoid circular imports
            # we implement a simpler check here
            token = auth_header.split(" ")[1]

            # In a real implementation, we would validate the token
            # For now, we'll just pass through and let individual endpoints handle auth
            response = await call_next(request)
            return response
        except HTTPException as e:
            # If authentication fails, return the error
            return JSONResponse(
                status_code=e.status_code,
                content={"detail": e.detail}
            )


# Helper function to get current user (to be used in route dependencies)
async def get_current_active_user(current_user: User = None) -> User:
    """
    Verify that the current user is active and return the user
    """
    if current_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication credentials were invalid",
            headers={"WWW-Authenticate": "Bearer"}
        )
    return current_user