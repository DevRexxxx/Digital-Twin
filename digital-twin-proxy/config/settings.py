from pydantic_settings import BaseSettings
from functools import lru_cache
import os


class Settings(BaseSettings):
    """Application configuration settings"""
    
    # LLM
    anthropic_api_key: str
    model: str = "claude-3-5-sonnet-20241022"
    
    # Supabase
    supabase_url: str
    supabase_key: str
    
    # APIs
    github_token: str = ""
    linkedin_token: str = ""
    hacker_news_api_key: str = ""
    
    # Notifications
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""
    
    # System
    environment: str = "development"
    log_level: str = "INFO"
    trust_threshold: float = 0.80
    voice_consistency_threshold: float = 0.80
    auto_post_days: int = 30
    relevance_threshold: float = 0.72
    
    class Config:
        env_file = ".env"
        case_sensitive = False

    @property
    def is_production(self) -> bool:
        return self.environment == "production"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
