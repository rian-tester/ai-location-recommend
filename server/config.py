"""
Configuration settings for the AI Location Recommender API
"""
from typing import Optional, List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    pydantic-settings automatically loads variables from a .env file.
    """
    
    # model_config tells pydantic-settings to load from a .env file.
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')
    
    # API Configuration
    API_HOST: str = "127.0.0.1"
    API_PORT: int = 8000
    API_DEBUG: bool = True
    
    # Google Maps API
    GOOGLE_MAPS_API_KEY: Optional[str] = None
    
    # Ollama Configuration
    OLLAMA_HOST: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3.2"
    
    # CORS Configuration
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
    ]
    
    # Application Settings
    APP_NAME: str = "AI Location Recommender API"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = "AI-powered location recommendations with Google Maps integration"
    
    # Request Timeouts
    OLLAMA_TIMEOUT: int = 30
    GMAPS_TIMEOUT: int = 10


# Global settings instance. When this is created, .env is loaded.
settings = Settings()


def get_settings() -> Settings:
    """Get application settings"""
    return settings


# Validation functions
def validate_google_maps_key() -> bool:
    """Check if Google Maps API key is configured and not a placeholder"""
    if not settings.GOOGLE_MAPS_API_KEY:
        return False
    
    key = settings.GOOGLE_MAPS_API_KEY.strip()
    
    if key.lower() in ["", "your_google_maps_api_key_here", "none", "null"]:
        return False
        
    # Real Google API keys are typically 39 characters long
    return len(key) > 30


def validate_ollama_connection() -> bool:
    """Check if Ollama is accessible (will be implemented in services)"""
    # This will be implemented in the ollama service
    return True
