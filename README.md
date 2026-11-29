# Game Top-Up Platform

A modular FastAPI-based game top-up platform for Uzbekistan.

## Stack

Python 3.12+, FastAPI, SQLAlchemy 2, Alembic, PostgreSQL 16, Redis 7, Jinja2 and vanilla JavaScript.\nThe Telegram bot will be a thin authenticated HTTP API client. No frontend framework is planned.

## Local development (Windows)

1. Install Python 3.12, Git and Docker Desktop (WSL 2 backend).
2. Copy `.env.example` to `.env` and set a local-only `APP_SECRET_KEY`.
3. Create a virtual environment: `py -3.12 -m venv .venv`.
4. Activate it: `.venv\Scripts\Activate.ps1`.
5. Install dependencies: `pip install -r requirements-dev.txt`.
6. Start infrastructure: `docker compose up -d db redis`.
7. Apply migrations: `alembic upgrade head`.
8. Start API: `uvicorn app.main:app --reload`.
9. Run tests: `pytest`.

Health endpoint: `/health`; readiness (requires PostgreSQL): `/health/ready`.

## Safety

No payment or supplier integration is enabled. Never commit real credentials.\nThis branch is a draft foundation and requires PostgreSQL verification before merge.

See `docs/` for architecture, database, security and development notes.
