"""Application configuration loaded from environment variables."""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Runtime settings. Every value can be overridden by an env var."""

    app_name: str = "Task Management REST API"
    app_version: str = "1.0.0"
    database_url: str = "sqlite:///./tasks.db"
    secret_key: str = "change-me-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    debug: bool = False

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
