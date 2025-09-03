import os
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Application settings
    app_name: str = "MediNova Healthcare API"
    app_version: str = "3.1.9"
    debug: bool = False
    
    # Security settings
    secret_key: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    
    # Database settings
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./medinova.db")
    
    # File upload settings
    upload_dir: str = "uploads"
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    allowed_file_types: list = ["application/pdf", "image/jpeg", "image/png", "text/plain"]
    
    # Email settings (for OTP and notifications)
    smtp_server: Optional[str] = os.getenv("SMTP_SERVER")
    smtp_port: Optional[int] = int(os.getenv("SMTP_PORT", "587"))
    smtp_username: Optional[str] = os.getenv("SMTP_USERNAME")
    smtp_password: Optional[str] = os.getenv("SMTP_PASSWORD")
    
    # External API settings
    google_maps_api_key: Optional[str] = os.getenv("GOOGLE_MAPS_API_KEY")
    
    # CORS settings
    cors_origins: list = ["*"]
    cors_allow_credentials: bool = True
    
    class Config:
        env_file = ".env"
        case_sensitive = False

# Create settings instance
settings = Settings()
