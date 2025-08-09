import os
from pydantic_settings import BaseSettings
from typing import List
from typing import Optional
class APISettings(BaseSettings):
    """API Configuration"""
    
    # API Settings
    app_name: str = "Financial RAG API"
    version: str = "1.0.0"
    debug: bool = False
    
    # Server Settings
    host: str = "0.0.0.0"
    port: int = 8000
    gemini_api_key: Optional[str] = None    
    # CORS Settings
    allowed_origins: List[str] = ["http://localhost:5173", "http://localhost:8080"]
    
    # File Upload Settings
    max_file_size_mb: int = 100
    allowed_file_extensions: List[str] = [".pdf"]
    upload_directory: str = "./uploads"
    
    # Logging
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"

settings = APISettings()