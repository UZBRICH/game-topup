from functools import lru_cache
from typing import Literal

from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: Literal["development", "test", "production"] = "development"
    app_secret_key: SecretStr
    database_url: str
    test_database_url: str | None = None
    redis_url: str = "redis://localhost:6379/0"
    session_cookie_name: str = "game_topup_session"
    session_ttl_seconds: int = 86400
    cookie_secure: bool = False
    allowed_hosts: list[str] = ["localhost", "127.0.0.1", "testserver"]
    log_level: str = "INFO"
    default_language: Literal["uz", "ru", "en"] = "uz"
    run_migrations_on_start: bool = False

    # Optional Telegram settings are read through Pydantic so local .env files work too.
    bot_token: SecretStr | None = None
    telegram_webhook_secret: SecretStr | None = None
    telegram_webhook_url: str | None = None
    mini_app_url: str | None = None
    admin_phone_number: str | None = None
    admin_telegram_username: str | None = None

    @field_validator("session_ttl_seconds")
    @classmethod
    def validate_ttl(cls, value: int) -> int:
        if value < 300:
            raise ValueError("Session TTL must be at least 300 seconds")
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()
