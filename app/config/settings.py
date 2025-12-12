"""Application settings loaded from .env file."""

from pydantic import BaseSettings


class Settings(BaseSettings):
    """Application configuration settings."""
    
    # MongoDB
    mongo_uri: str = "mongodb://localhost:27017"
    master_db_name: str = "organization_master"
    admin_collection_name: str = "admins"
    
    # JWT
    jwt_secret: str = "your-super-secret-key-change-in-production"
    access_token_expire_seconds: int = 3600
    
    # Environment
    app_env: str = "development"
    
    class Config:
        """Load from .env file."""
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
