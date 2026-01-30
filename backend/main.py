"""FastAPI application factory."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from datetime import datetime
import logging

from backend.routes import health, dashboard, credentials, tickets
from backend.middleware import LoggingMiddleware, global_exception_handler
from backend.database import DatabaseConnection
from backend.config import settings

# Setup logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(settings.log_file)
    ]
)

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    """
    Application factory function.
    
    Creates and configures FastAPI instance with:
    - CORS middleware
    - Request logging middleware
    - Error handling
    - Database initialization
    - Router registration
    """
    
    # Initialize database
    db = DatabaseConnection()
    logger.info("Database initialized successfully")
    
    # Create FastAPI app
    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        description="EasyView Backend - Staff Availability & Jira Integration"
    )
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.api_cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Add logging middleware
    app.add_middleware(LoggingMiddleware)
    
    # Register routers
    app.include_router(health.router)
    app.include_router(dashboard.router)
    app.include_router(credentials.router)
    app.include_router(tickets.router)
    
    # Add exception handlers
    @app.exception_handler(Exception)
    async def exception_handler(request, exc):
        return await global_exception_handler(request, exc)
    
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request, exc):
        return JSONResponse(
            status_code=422,
            content={
                "success": False,
                "error": "Validation error",
                "details": exc.errors(),
                "timestamp": datetime.now().isoformat()
            }
        )
    
    # Startup event
    @app.on_event("startup")
    async def startup_event():
        logger.info(f"Starting {settings.app_name} in {settings.environment} mode")
    
    # Shutdown event
    @app.on_event("shutdown")
    async def shutdown_event():
        logger.info(f"Shutting down {settings.app_name}")
    
    return app


# Create application instance
app = create_app()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=settings.api_host,
        port=settings.api_port,
        log_level=settings.log_level.lower(),
        reload=settings.debug
    )
