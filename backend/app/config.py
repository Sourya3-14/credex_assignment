from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

_BACKEND_ENV = Path(__file__).resolve().parent.parent / ".env"


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env file."""

    gemini_api_key: str = "my-gemini-api-key"
    gemini_model: str = "gemini-3.5-flash-lite"
    llm_timeout_seconds: float = 8.0
    daily_llm_spend_cap_usd: float = 4.50
    max_intake_chars: int = 2000
    rate_limit_per_hour: int = 10
    cors_origins: str = "http://localhost:5173"

    model_config = SettingsConfigDict(env_file=_BACKEND_ENV, env_file_encoding="utf-8", extra="ignore")


settings = Settings()
