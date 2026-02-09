from pydantic_settings import BaseSettings
from functools import lru_cache
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # API Keys
    google_api_key: str = ""
    semantic_scholar_api_key: str = ""
    serper_api_key: str = ""  # Optional: for shadow search fallback
    clerk_secret_key: str = ""  # Clerk authentication
    
    # Application Settings
    app_name: str = "The Archaeologist"
    debug: bool = True
    
    # Vector DB Settings (ChromaDB)
    chroma_persist_directory: str = "./chroma_db"
    
    # Gemini Settings
    gemini_model: str = "gemini-2.0-flash"
    gemini_vision_model: str = "gemini-2.0-flash"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
