# Game Top-Up Platform

A modular FastAPI-based game top-up platform for Uzbekistan.

## Stack

Python 3.12+, FastAPI, SQLAlchemy 2, Alembic, PostgreSQL 16, Redis 7, Jinja2 and vanilla JavaScript.
The Telegram bot will be a thin authenticated HTTP API client. No frontend framework is planned.

## Local development (Windows)

1. Install Python 3.12, Git and Docker Desktop (WSL 2 backend).
2. Copy `.env.example` to `.env` and set a local-only `APP_SECRET_KEY`.
3. Create a virtual environment: `py -3.12 -m venv .venv`.
4. Activate it: `.venv\Scripts\Activate.ps1`.
5. Install dependencies: `pip install -r requirements-dev.txt`.
6. Start infrastructure: `docker compose up -d db redis`.
7. Apply migrations: `alembic upgrade head`.
8. Start API: `uvicorn app.main:app --reload`.
9. Build the storefront CSS: `python scripts/build_css.py` (use `--watch` while editing templates).
10. Run tests: `python -m pytest`.

The storefront is at `http://localhost:8000/` and redirects to `/uz/`. Without the CSS build step pages
load but are unstyled.

## Storefront

Public pages are server-rendered Jinja2 under `/uz`, `/ru` and `/en` (`app/web/`), with vanilla ES-module
JavaScript and Tailwind CSS built by the standalone CLI (no Node.js needed). Fonts are self-hosted.
CSS is built at deploy time (the `Dockerfile` runs `scripts/build_css.py`) and is not committed.

Ordering, payments, accounts, tracking and support are interface only until the backend contracts
exist; see `docs/FRONTEND_INTEGRATION.md`. UI text lives in `app/web/locales/*.json`.

Health endpoint: `/health`; readiness (requires PostgreSQL): `/health/ready`.

## Safety

No payment or supplier integration is enabled. Never commit real credentials.

See `docs/` for architecture, database, security and development notes.


## Telegram preview bot and Mini App

The Telegram experience is preview-only and shares the same five launch games as the storefront.
It uses an illustrative demo catalog; prices are not live offers. The bot does not create orders,
accept payments, call suppliers or perform top-ups.

- Set `BOT_TOKEN` to a bot token created with Telegram's official BotFather.
- Set `MINI_APP_URL` to the public HTTPS URL for the Mini App, for example
  `https://your-domain.example/uz/miniapp`.
- Start the API as usual, then run the bot as a **separate process/service**:
  `python -m app.telegram.bot`.
- Open the Mini App directly at `/{uz|ru|en}/miniapp` for browser preview.

Do not put bot tokens in source control or share them in chat. The Mini App currently displays
only demo data; Telegram `initData` is not used for authentication. Before adding real accounts,
orders or payments, the backend must validate Telegram `initData` server-side and define the
appropriate authorization, CSRF and rate-limit protections. Never treat client-provided Telegram
user data as trusted.
