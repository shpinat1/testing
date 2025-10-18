"""
Application configuration using Pydantic settings
"""

from typing import List
from pydantic_settings import BaseSettings
from pydantic import field_validator


class Settings(BaseSettings):
    """Application settings"""
    
    # Database
    POSTGRES_HOST: str = "postgres"
    POSTGRES_DB: str = "smartbot"
    POSTGRES_USER: str = "smartbot"
    POSTGRES_PASSWORD: str = "smartbot"
    
    # Redis
    REDIS_URL: str = "redis://redis:6379/0"
    
    # Security
    SECRET_KEY: str = "change-me-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 14
    ALGORITHM: str = "HS256"
    
    # CORS
    CORS_ORIGINS: str = "http://localhost:5173"
    
    # AI Configuration
    USE_LLM: bool = False
    GEMINI_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    
    @property
    def database_url(self) -> str:
        """Get database URL"""
        return (
            f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:5432/{self.POSTGRES_DB}"
        )
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
