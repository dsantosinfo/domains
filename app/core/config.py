"""Core configuration for the application."""

from pydantic_settings import BaseSettings
from functools import lru_cache
import os


class Settings(BaseSettings):
    """Application settings."""
    
    # App
    APP_NAME: str = "DomainSearchAI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # API
    API_PREFIX: str = "/api/v1"
    
    # Security (Sprint 3)
    SECRET_KEY: str = "your-secret-key-min-32-chars-change-in-prod"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 hours
    
    # Database (Sprint 3)
    # Use SQLite for local dev, PostgreSQL for production
    DATABASE_URL: str = "sqlite+aiosqlite:///:memory:" if os.getenv("TESTING") else "postgresql+asyncpg://postgres:postgres@db:5432/domainsearch"
    
    # Redis/Celery (Sprint 4)
    REDIS_URL: str = "redis://redis:6379/0"
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    
    # Domain Generator
    MAX_DOMAINS_GENERATED: int = 500
    DEFAULT_TLDS: list[str] = [".com", ".io", ".ai", ".co", ".net"]
    
    # Domain Checker
    CHECKER_TIMEOUT: int = 5
    CHECKER_MAX_RETRIES: int = 3
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
