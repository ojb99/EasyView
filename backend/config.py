"""Backend configuration."""

from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings."""
    
    # Application
    app_name: str = "EasyView"
    environment: str = "development"
    debug: bool = True
    
    # API
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    api_cors_origins: List[str] = ["*"]
    
    # Database
    database_url: str = "sqlite:///./data/easyview.db"
    
    # Logging
    log_level: str = "INFO"
    log_file: str = "easyview.log"
    
    # OAuth (Phase 4)
    google_client_id: str = ""
    google_client_secret: str = ""
    microsoft_client_id: str = ""
    microsoft_client_secret: str = ""
    oauth_redirect_uri: str = "http://localhost:8501/auth/callback"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Create global settings instance
settings = Settings()
