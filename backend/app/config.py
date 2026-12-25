from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

_BACKEND_ENV = Path(__file__).resolve().parent.parent / ".env"


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env file."""

    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"
    llm_timeout_seconds: float = 12.0
    daily_llm_spend_cap_usd: float = 4.50
    max_intake_chars: int = 2000
    rate_limit_per_hour: int = 10
    report_rate_limit_per_hour: int = 5
    cors_origins: str = "http://localhost:5173"

    database_url: str = ""
    resend_api_key: str = ""
    resend_from_email: str = "Meterline Optimizer <onboarding@resend.dev>"
    public_app_url: str = "http://localhost:5173"
    public_api_url: str = "http://localhost:8000"
    admin_secret: str = ""

    model_config = SettingsConfigDict(env_file=_BACKEND_ENV, env_file_encoding="utf-8", extra="ignore")


settings = Settings()
