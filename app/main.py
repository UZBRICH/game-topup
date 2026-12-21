"""FastAPI application and optional Telegram webhook lifecycle."""
import asyncio
import logging
from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import urlsplit

from aiogram import Bot, Dispatcher
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError, TelegramUnauthorizedError
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.api.demo_orders import router as demo_orders_router
from app.api.account_orders import router as account_orders_router
from app.api.account_real_orders import router as account_real_orders_router
from app.api.admin import router as admin_router
from app.api.admin_fulfillment import router as admin_fulfillment_router
from app.api.support import router as support_router
from app.api.admin_support import router as admin_support_router
from app.api.admin_catalog import router as admin_catalog_router
from app.api.admin_analytics import router as admin_analytics_router
from app.api.admin_suppliers import router as admin_suppliers_router
from app.api.news import router as news_router
from app.api.health import router as health_router
from app.api.telegram_account import router as telegram_account_router
from app.api.telegram_demo_orders import router as telegram_demo_orders_router
from app.api.telegram_support import router as telegram_support_router
from app.api.telegram_login import router as telegram_login_router
from app.config import get_settings
from app.core.errors import install_error_handlers
from app.core.logging import configure_logging
from app.telegram.bot import router as telegram_bot_router
from app.telegram.webhook import router as telegram_webhook_router
from app.web import install_web

logger = logging.getLogger(__name__)
WEBHOOK_SECRET_CHARACTERS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-"
API_MUTATION_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})


def run_database_migrations() -> None:
    """Apply pending Alembic migrations before the application accepts traffic."""
    from alembic import command
    from alembic.config import Config

    alembic_config = Path(__file__).resolve().parents[1] / "alembic.ini"
    command.upgrade(Config(str(alembic_config)), "head")


async def _register_telegram_webhook(
    bot: Bot,
    *,
    webhook_url: str,
    webhook_secret: str,
    allowed_updates: list[str],
) -> None:
    """Keep retrying transient Telegram API failures without taking down the storefront."""
    retry_delay = 5
    while True:
        try:
            await bot.set_webhook(
                url=webhook_url,
                secret_token=webhook_secret,
                allowed_updates=allowed_updates,
            )
            logger.info("Telegram preview webhook registered.")
            return
        except (TelegramBadRequest, TelegramForbiddenError, TelegramUnauthorizedError) as exc:
            logger.error(
                "Telegram webhook registration was rejected (%s); automatic retries stopped. "
                "Check the bot token, webhook URL and Telegram webhook configuration.",
                type(exc).__name__,
            )
            return
        except Exception as exc:
            logger.warning(
                "Telegram webhook registration failed (%s); retrying in %s seconds.",
                type(exc).__name__,
                retry_delay,
            )
            await asyncio.sleep(retry_delay)
            retry_delay = min(retry_delay * 2, 300)


@asynccontextmanager
async def lifespan(application: FastAPI):
    configure_logging()
    application.state.telegram_bot = None
    application.state.telegram_dispatcher = None
    application.state.telegram_webhook_secret = None

    webhook_task = None
    settings = get_settings()
    if settings.run_migrations_on_start:
        logger.info("Applying pending database migrations before serving requests.")
        try:
            await asyncio.to_thread(run_database_migrations)
        except Exception:
            logger.exception("Database migrations failed; refusing to start application.")
            raise
        logger.info("Database migrations completed.")

    token = settings.bot_token.get_secret_value().strip() if settings.bot_token else ""
    webhook_secret = (
        settings.telegram_webhook_secret.get_secret_value().strip()
        if settings.telegram_webhook_secret
        else ""
    )
    webhook_url = (settings.telegram_webhook_url or "").strip()

    if any((token, webhook_secret, webhook_url)):
        if not all((token, webhook_secret, webhook_url)):
            raise RuntimeError(
                "Telegram webhook requires BOT_TOKEN, TELEGRAM_WEBHOOK_SECRET "
                "and TELEGRAM_WEBHOOK_URL."
            )
        if not webhook_url.startswith("https://"):
            raise RuntimeError("TELEGRAM_WEBHOOK_URL must be an HTTPS URL.")
        if not (1 <= len(webhook_secret) <= 256) or any(
            char not in WEBHOOK_SECRET_CHARACTERS for char in webhook_secret
        ):
            raise RuntimeError(
                "TELEGRAM_WEBHOOK_SECRET must be 1-256 characters using "
                "letters, digits, underscores or hyphens."
            )

        bot = Bot(token=token)
        dispatcher = Dispatcher()
        dispatcher.include_router(telegram_bot_router)
        application.state.telegram_bot = bot
        application.state.telegram_dispatcher = dispatcher
        application.state.telegram_webhook_secret = webhook_secret
        webhook_task = asyncio.create_task(
            _register_telegram_webhook(
                bot,
                webhook_url=webhook_url,
                webhook_secret=webhook_secret,
                allowed_updates=dispatcher.resolve_used_update_types(),
            ),
            name="telegram-webhook-registration",
        )
    else:
        logger.info("Telegram preview bot is disabled; BOT_TOKEN is not configured.")

    try:
        yield
    finally:
        if webhook_task is not None:
            webhook_task.cancel()
            try:
                await webhook_task
            except asyncio.CancelledError:
                pass
        if application.state.telegram_bot is not None:
            await application.state.telegram_bot.session.close()


app = FastAPI(title="Game Top-Up API", version="0.1.0", lifespan=lifespan)
install_error_handlers(app)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=get_settings().allowed_hosts)


def _is_same_origin_mutation(request: Request) -> bool:
    """Reject browser mutations initiated by a different origin."""
    fetch_site = request.headers.get("sec-fetch-site", "").lower()
    if fetch_site and fetch_site not in {"same-origin", "none"}:
        return False

    origin = request.headers.get("origin")
    if not origin:
        return True

    try:
        parsed = urlsplit(origin)
        if (
            parsed.scheme not in {"http", "https"}
            or not parsed.netloc
            or parsed.username is not None
            or parsed.password is not None
            or parsed.path not in {"", "/"}
            or parsed.query
            or parsed.fragment
        ):
            return False

        request_host = request.headers.get("host", "")
        if not request_host or parsed.netloc.casefold() != request_host.casefold():
            return False

        expected_scheme = (
            "https" if get_settings().app_env == "production" else request.url.scheme
        )
        return parsed.scheme == expected_scheme
    except (TypeError, ValueError):
        return False


@app.middleware("http")
async def secure_api_requests(request: Request, call_next):
    """Protect browser API mutations and keep API responses out of shared caches."""
    is_api = request.url.path.startswith("/api/")
    if is_api and request.method in API_MUTATION_METHODS:
        if not _is_same_origin_mutation(request):
            response = JSONResponse(
                status_code=403,
                content={"detail": "Cross-origin API requests are not allowed"},
            )
            response.headers["Cache-Control"] = "private, no-store"
            return response

    response = await call_next(request)
    if is_api:
        response.headers["Cache-Control"] = "private, no-store"
    return response


app.include_router(health_router)
app.include_router(demo_orders_router)
app.include_router(account_orders_router)
app.include_router(account_real_orders_router)
app.include_router(admin_router)
app.include_router(admin_fulfillment_router)
app.include_router(support_router)
app.include_router(admin_support_router)
app.include_router(admin_catalog_router)
app.include_router(admin_analytics_router)
app.include_router(admin_suppliers_router)
app.include_router(news_router)
app.include_router(telegram_webhook_router)
app.include_router(telegram_account_router)
app.include_router(telegram_demo_orders_router)
app.include_router(telegram_support_router)
app.include_router(telegram_login_router)
install_web(app)
