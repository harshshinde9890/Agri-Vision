from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


# Project root:
# backend/
BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    # Application
    app_name: str = "AgriIntel AI"
    environment: str = "development"

    # Market Price API
    market_api_key: str
    market_resource_id: str
    market_base_url: str

    # Database
    database_url: str | None = None

    # Google Gemini (optional until the AI Crop Advisor is used)
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-2.5-flash"

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


settings = Settings()