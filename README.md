# Game Top-Up Platform

A modular FastAPI-based game top-up platform for Uzbekistan.

## Stack

Python 3.12+, FastAPI, SQLAlchemy 2, Alembic, PostgreSQL 16, Redis 7, Jinja2 and vanilla JavaScript.
The Telegram bot is a thin Aiogram client attached to FastAPI through a webhook. No frontend framework is planned.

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

Live payments and email/password registration remain unavailable. Telegram-verified website sign-in, private account-linked demo order history, and signed-in customer support requests are available. All orders and support workflows remain preview-only; see `docs/FRONTEND_INTEGRATION.md`, which also lists the Render settings (`PORT`, `FORWARDED_ALLOW_IPS`). UI text lives in `app/web/locales/*.json`.

Health endpoint: `/health`; readiness (requires PostgreSQL): `/health/ready`.

## Telegram preview bot and Mini App

The Telegram experience is preview-only and uses the same shared game catalogue as the storefront and Mini App.
Prices are illustrative, not live offers. The bot does not create orders, accept payments, call
suppliers or perform top-ups.

Configure these environment variables on the **same Render Web Service** as the FastAPI app:

- `BOT_TOKEN`: token from Telegram's official BotFather.
- `TELEGRAM_WEBHOOK_SECRET`: a private random string of 1-256 letters, digits, underscores or hyphens.
- `TELEGRAM_WEBHOOK_URL`: the full HTTPS endpoint, for example
  `https://your-service.onrender.com/telegram/webhook`.
- `MINI_APP_URL`: the full HTTPS Mini App URL, for example
  `https://your-service.onrender.com/uz/miniapp`.

After saving these variables, redeploy the Web Service. At startup the app registers the webhook
with Telegram; incoming updates are authenticated using Telegram's
`X-Telegram-Bot-Api-Secret-Token` header. Do not run the old polling process at the same time.
Render's free Web Service may sleep when idle, so the first Telegram message after inactivity can
take longer while the service wakes up.

Open the Mini App directly at `/uz/miniapp`, `/ru/miniapp` or `/en/miniapp` for browser preview.
The Mini App validates Telegram `initData` server-side with `BOT_TOKEN` and matches the signed
Telegram user ID to a phone-verified `telegram_identities` record. Open it from the bot's HTTPS
Mini App button; a normal browser preview has no Telegram identity. Keep migration
`0002_telegram_identity` applied to the same PostgreSQL database used by the bot and web service.
Never trust client-provided Telegram user data.

Website sign-in is available at `/{lang}/account/login` through a Telegram-delivered one-time code:
request a code, open the generated bot deep link, and enter the code on the website. The code expires
after five minutes, is single-use, and allows five attempts. The bot only issues it to an already
phone-verified Telegram identity. Redis (`REDIS_URL`) is required for these short-lived challenges.
A signed, HttpOnly session cookie is issued after verification; account-linked order history and
live checkout features are not enabled by this sign-in change.

## Safety

No payment or supplier integration is enabled. Never commit real credentials.

See `docs/` for architecture, database, security and development notes.


## Customer order privacy and operator access

Signed-in customers see only preview orders created while their verified Telegram session is active.
Guest checkout remains available, but guest orders are not linked to a customer cabinet. Public
order-number plus phone/email lookup is disabled; `/api/account/orders` filters by the signed
session's user ID.

The operator role is bootstrapped only when a verified Telegram account matches BOTH private
Render environment variables:

- `ADMIN_PHONE_NUMBER`: the phone number shared by the owner through Telegram contact verification.
- `ADMIN_TELEGRAM_USERNAME`: the owner's Telegram username without the leading at-sign.

Set these values in the Render service environment, not in source code. The Telegram username is
captured from Telegram-authenticated bot updates / Mini App initData; a value typed into a website
form is never trusted. After setting them, the owner should sign in again through the Telegram
website-login flow. The existing `admin_users` role record is then created as `operator`.

The operator dashboard is `/uz/admin` (also `/ru/admin` and `/en/admin`). It can view all demo
orders and change only demo statuses. It does not process payments, refunds, supplier requests or
real top-ups. Every status change is written to the immutable admin audit log.
