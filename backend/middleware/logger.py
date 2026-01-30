"""Request/response logging middleware."""

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from datetime import datetime
import logging
import time

logger = logging.getLogger(__name__)


class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware for logging all incoming requests and responses."""
    
    async def dispatch(self, request: Request, call_next):
        """Log incoming request and outgoing response."""
        
        # Log incoming request
        logger.info(
            f"[{datetime.now().isoformat()}] {request.method} {request.url.path} "
            f"from {request.client.host if request.client else 'unknown'}"
        )
        
        # Measure response time
        start_time = time.time()
        response = await call_next(request)
        process_time = time.time() - start_time
        
        # Log response
        logger.info(
            f"[{datetime.now().isoformat()}] {request.method} {request.url.path} "
            f"completed with status {response.status_code} in {process_time:.3f}s"
        )
        
        return response
