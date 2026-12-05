from fastapi.testclient import TestClient

import app.main as main
from app.config import get_settings


def test_lifespan_runs_database_migrations_when_enabled(monkeypatch):
    monkeypatch.setenv("RUN_MIGRATIONS_ON_START", "true")
    get_settings.cache_clear()
    calls = []
    monkeypatch.setattr(main, "run_database_migrations", lambda: calls.append("ran"))

    try:
        with TestClient(main.app):
            pass
    finally:
        get_settings.cache_clear()

    assert calls == ["ran"]


def test_lifespan_skips_database_migrations_when_disabled(monkeypatch):
    monkeypatch.setenv("RUN_MIGRATIONS_ON_START", "false")
    get_settings.cache_clear()
    calls = []
    monkeypatch.setattr(main, "run_database_migrations", lambda: calls.append("ran"))

    try:
        with TestClient(main.app):
            pass
    finally:
        get_settings.cache_clear()

    assert calls == []
