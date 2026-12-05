from app.config import Settings, get_settings


def test_settings_validate_language():
    settings = Settings(
        _env_file=None,
        app_secret_key="local-test-secret-key",
        database_url="postgresql+asyncpg://u:p@localhost/db",
        default_language="uz",
    )
    assert settings.default_language == "uz"


def test_optional_telegram_settings_are_loaded_from_environment(monkeypatch):
    monkeypatch.setenv("APP_SECRET_KEY", "test-only-secret-key-not-for-production")
    monkeypatch.setenv("DATABASE_URL", "postgresql+asyncpg://test:test@localhost/test_db")
    monkeypatch.setenv("BOT_TOKEN", "123456:example-token")
    monkeypatch.setenv("TELEGRAM_WEBHOOK_SECRET", "test-webhook-secret")
    monkeypatch.setenv("TELEGRAM_WEBHOOK_URL", "https://example.test/telegram/webhook")
    monkeypatch.setenv("MINI_APP_URL", "https://example.test/uz/miniapp")

    get_settings.cache_clear()
    try:
        settings = get_settings()
        assert settings.bot_token is not None
        assert settings.bot_token.get_secret_value() == "123456:example-token"
        assert settings.telegram_webhook_secret is not None
        assert settings.telegram_webhook_secret.get_secret_value() == "test-webhook-secret"
        assert settings.telegram_webhook_url == "https://example.test/telegram/webhook"
        assert settings.mini_app_url == "https://example.test/uz/miniapp"
    finally:
        get_settings.cache_clear()
