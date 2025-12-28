"""Application configuration using pydantic-settings."""

import os
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings."""

    # API Keys
    ZAI_API_KEY: str = Field(..., description="z.ai API key for AI features")
    ZAI_BASE_URL: str = Field(
        default="https://api.z.ai/v1",
        description="z.ai API base URL"
    )

    # Security
    SECRET_KEY: str = Field(
        ...,
        description="Secret key for JWT token signing"
    )
    ALGORITHM: str = Field(default="HS256", description="JWT algorithm")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        default=15,
        description="Access token expiration in minutes"
    )

    # Database
    DATABASE_URL: str = Field(
        default="sqlite:///./applyright.db",
        description="Database connection URL"
    )

    # CORS
    ALLOWED_ORIGINS: List[str] = Field(
        default=["http://localhost:5173", "http://localhost:3000"],
        description="Allowed CORS origins"
    )

    # AI Settings
    AI_MODEL: str = Field(default="gpt-4o", description="Default AI model")
    AI_MAX_TOKENS: int = Field(default=4000, description="Max tokens for AI response")
    AI_TEMPERATURE: float = Field(default=0.7, description="AI temperature (0-1)")
    AI_TIMEOUT: int = Field(default=30, description="AI request timeout in seconds")

    # Rate Limits
    DAILY_GENERATION_LIMIT: int = Field(
        default=10,
        description="Daily resume generation limit for free tier"
    )

    # File Upload
    MAX_FILE_SIZE: int = Field(default=5242880, description="Max file size in bytes (5MB)")
    ALLOWED_EXTENSIONS: List[str] = Field(
        default=[".pdf"],
        description="Allowed file extensions"
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


settings = Settings()
