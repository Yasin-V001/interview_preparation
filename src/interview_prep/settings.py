"""
Configuration management for the Interview Preparation Agent.

Uses pydantic-settings for type-safe configuration with environment variable support.
"""

from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # LLM Configuration
    openrouter_api_key: Optional[str] = Field(
        default=None, description="OpenRouter API key for LLM operations"
    )
    openrouter_model_name: str = Field(default="openai/gpt-4o-mini", description="OpenRouter model to use")
    model_name: str = Field(default="openai/gpt-4o-mini", description="LLM model to use")
    temperature: float = Field(default=0.7, description="LLM temperature for generation")
    max_retries: int = Field(default=3, description="Maximum retry attempts for LLM calls")

    # Search Configuration (for future integrations)
    serper_api_key: Optional[str] = Field(
        default=None, description="Serper API key for web search"
    )
    news_api_key: Optional[str] = Field(
        default=None, description="News API key for company news research"
    )

    # Application Settings
    log_level: str = Field(default="INFO", description="Logging level")
    debug_mode: bool = Field(default=False, description="Enable debug logging")
    frontend_url: str = Field(
        default="http://localhost:3000",
        description="Allowed frontend origin(s) for CORS, comma separated"
    )


# Global settings instance
settings = Settings()
