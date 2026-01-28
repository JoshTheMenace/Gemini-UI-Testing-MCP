"""Configuration management for Gemini UI Testing."""

from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Gemini API settings
    gemini_api_key: str = Field(default="", description="Gemini API key")
    gemini_model: str = Field(
        default="gemini-2.0-flash",
        description="Gemini model to use for vision analysis",
    )

    # Browser settings
    browser_headless: bool = Field(
        default=True,
        description="Run browser in headless mode",
    )
    browser_type: Literal["chromium", "firefox", "webkit"] = Field(
        default="chromium",
        description="Browser type to use",
    )

    # Directory settings
    tests_dir: Path = Field(
        default=Path("./tests"),
        description="Directory containing test files",
    )
    artifacts_dir: Path = Field(
        default=Path("./artifacts"),
        description="Directory for screenshots and videos",
    )

    def ensure_directories(self) -> None:
        """Ensure required directories exist."""
        self.tests_dir.mkdir(parents=True, exist_ok=True)
        self.artifacts_dir.mkdir(parents=True, exist_ok=True)


# Global settings instance
_settings: Settings | None = None


def get_settings() -> Settings:
    """Get the global settings instance."""
    global _settings
    if _settings is None:
        _settings = Settings()
        _settings.ensure_directories()
    return _settings
