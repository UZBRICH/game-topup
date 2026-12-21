"""Storefront routes. Pages live under /uz, /ru and /en; ``/`` redirects to the default language."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, FastAPI, Request
from fastapi.responses import FileResponse, HTMLResponse, PlainTextResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from datetime import datetime, timezone
from sqlalchemy import desc, or_, select

from app.database import SessionLocal
from app.models.entities import NewsArticle
from fastapi.templating import Jinja2Templates
from jinja2 import pass_context

from app.web import catalog
from app.web.games import GAMES, GAMES_BY_SLUG, GENRES
from app.web.i18n import (
    CURRENCY_UNIT,
    DEFAULT_LANGUAGE,
    LANGUAGE_NAMES,
    LANGUAGES,
    format_uzs,
    translate,
)
from app.web.site import DEMO_MODE, SITE_NAME

BASE_DIR = Path(__file__).parent

# Scripts, styles and fonts are all served from this origin; no inline code is used.
SECURITY_HEADERS = {
    "Content-Security-Policy": (
        "default-src 'self'; img-src 'self' data: https://www.pubgmobile.com; style-src 'self'; script-src 'self'; "
        "font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'; "
        "form-action 'self'; frame-ancestors 'none'"
    ),
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
}

templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


@pass_context
def _t(context, key: str, **params: object) -> str:
    return translate(context["lang"], key, **params)


@pass_context
def _uzs(context, amount: int) -> str:
    return format_uzs(amount, context["lang"])


templates.env.globals.update(
    t=_t,
    site_name=SITE_NAME,
    demo_mode=DEMO_MODE,
    language_names=LANGUAGE_NAMES,
    languages=LANGUAGES,
)
templates.env.filters["uzs"] = _uzs

router = APIRouter()


def _language(lang: str):
    def set_language(request: Request) -> None:
        request.state.lang = lang

    return set_language


def render(request: Request, template: str, *, status_code: int = 200, **context: object):
    lang: str = request.state.lang
    path = request.url.path
    rest = path[len(lang) + 1 :] or "/"
    origin = str(request.base_url).rstrip("/")
    alternates = {code: f"/{code}{rest}" for code in LANGUAGES}
    context.update(
        lang=lang,
        alternates=alternates,
        canonical_url=origin + alternates[lang],
        absolute_alternates={code: origin + url for code, url in alternates.items()},
        origin=origin,
        currency_unit=CURRENCY_UNIT[lang],
    )
    response = templates.TemplateResponse(request, template, context, status_code=status_code)
    response.headers.update(SECURITY_HEADERS)
    return response


@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
    latest_news = []
    try:
        async with SessionLocal() as session:
            news_result = await session.execute(select(NewsArticle).where(
                NewsArticle.status == "published",
                or_(NewsArticle.publish_at.is_(None), NewsArticle.publish_at <= datetime.now(timezone.utc)),
            ).order_by(desc(NewsArticle.featured), desc(NewsArticle.published_at)).limit(3))
            latest_news = [{"slug": row.slug, "title": getattr(row, f"title_{request.state.lang}"),
                "excerpt": getattr(row, f"excerpt_{request.state.lang}"), "category": row.category,
                "cover_image_url": row.cover_image_url} for row in news_result.scalars().all()]
    except Exception:
        latest_news = []
    package_availability = {game.slug: catalog.has_packages(game.slug) for game in GAMES}
    return render(
        request, "pages/home.html", games=GAMES, genres=GENRES,
        package_availability=package_availability, latest_news=latest_news,
    )


@router.get("/games/{slug}", response_class=HTMLResponse)
async def game_page(request: Request, slug: str):
    game = GAMES_BY_SLUG.get(slug)
    if game is None:
        return render(request, "pages/404.html", status_code=404)
    packages = await catalog.list_packages(slug)
    return render(request, "pages/game.html", game=game, packages=packages)




@router.get("/news", response_class=HTMLResponse)
async def news_page(request: Request):
    lang = request.state.lang
    now = datetime.now(timezone.utc)
    async with SessionLocal() as session:
        result = await session.execute(select(NewsArticle).where(
            NewsArticle.status == "published",
            or_(NewsArticle.publish_at.is_(None), NewsArticle.publish_at <= now),
        ).order_by(desc(NewsArticle.featured), desc(NewsArticle.published_at)).limit(30))
        articles = [{"slug": row.slug, "title": getattr(row, f"title_{lang}"),
            "excerpt": getattr(row, f"excerpt_{lang}"), "category": row.category,
            "cover_image_url": row.cover_image_url, "published_at": row.published_at.isoformat() if row.published_at else ""}
            for row in result.scalars().all()]
    return render(request, "pages/news.html", articles=articles)


@router.get("/news/{slug}", response_class=HTMLResponse)
async def news_article(request: Request, slug: str):
    lang = request.state.lang
    now = datetime.now(timezone.utc)
    async with SessionLocal() as session:
        result = await session.execute(select(NewsArticle).where(
            NewsArticle.slug == slug, NewsArticle.status == "published",
            or_(NewsArticle.publish_at.is_(None), NewsArticle.publish_at <= now)))
        row = result.scalar_one_or_none()
    if row is None:
        return render(request, "pages/404.html", status_code=404)
    article = {"slug": row.slug, "title": getattr(row, f"title_{lang}"),
        "excerpt": getattr(row, f"excerpt_{lang}"), "body": getattr(row, f"body_{lang}"),
        "category": row.category, "game_slug": row.game_slug, "cover_image_url": row.cover_image_url,
        "published_at": row.published_at.isoformat() if row.published_at else ""}
    return render(request, "pages/news_article.html", article=article)


@router.get("/admin/news", response_class=HTMLResponse)
async def admin_news_page(request: Request):
    return render(request, "pages/admin_news.html")

@router.get("/miniapp", response_class=HTMLResponse)
async def telegram_miniapp(request: Request):
    """Telegram Web App preview; it never creates orders or initiates payments."""
    response = render(request, "pages/miniapp.html", noindex=True)
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; img-src 'self' data: https://www.pubgmobile.com; style-src 'self'; "
        "script-src 'self' https://telegram.org; font-src 'self'; connect-src 'self'; "
        "object-src 'none'; base-uri 'self'; form-action 'self'; "
        "frame-ancestors https://web.telegram.org https://*.telegram.org https://t.me"
    )
    return response


@router.get("/checkout", response_class=HTMLResponse)
async def checkout(request: Request):
    return render(request, "pages/checkout.html")


@router.get("/track", response_class=HTMLResponse)
async def track(request: Request):
    return render(request, "pages/track.html")


@router.get("/account", response_class=HTMLResponse)
async def account(request: Request):
    return render(request, "pages/account.html")


@router.get("/admin", response_class=HTMLResponse)
async def admin_dashboard(request: Request):
    return render(request, "pages/admin.html")


@router.get("/account/login", response_class=HTMLResponse)
async def login(request: Request):
    return render(request, "pages/login.html")


@router.get("/account/register", response_class=HTMLResponse)
async def register(request: Request):
    return render(request, "pages/register.html")


@router.get("/support", response_class=HTMLResponse)
async def support(request: Request):
    return render(request, "pages/support.html")


@router.get("/admin/support", response_class=HTMLResponse)
async def admin_support(request: Request):
    return render(request, "pages/admin_support.html")


@router.get("/admin/catalog", response_class=HTMLResponse)
async def admin_catalog(request: Request):
    return render(request, "pages/admin_catalog.html")


@router.get("/admin/analytics", response_class=HTMLResponse)
async def admin_analytics(request: Request):
    return render(request, "pages/admin_analytics.html")


@router.get("/admin/suppliers", response_class=HTMLResponse)
async def admin_suppliers(request: Request):
    return render(request, "pages/admin_suppliers.html")


@router.get("/{rest:path}", response_class=HTMLResponse, include_in_schema=False)
async def not_found(request: Request, rest: str):
    return render(request, "pages/404.html", status_code=404)


root_router = APIRouter()
NOINDEX_PAGES = ("checkout", "track", "account", "admin", "support")


@root_router.get("/", include_in_schema=False)
async def root() -> RedirectResponse:
    return RedirectResponse(f"/{DEFAULT_LANGUAGE}/", status_code=302)


@root_router.get("/favicon.ico", include_in_schema=False)
async def favicon() -> FileResponse:
    """Serve the storefront favicon at the conventional browser path."""
    return FileResponse(BASE_DIR / "static" / "images" / "favicon.svg", media_type="image/svg+xml")


@root_router.get("/robots.txt", include_in_schema=False)
async def robots(request: Request) -> PlainTextResponse:
    lines = ["User-agent: *", "Allow: /"]
    lines += [f"Disallow: /{lang}/{page}" for lang in LANGUAGES for page in NOINDEX_PAGES]
    lines.append(f"Sitemap: {str(request.base_url).rstrip('/')}/sitemap.xml")
    return PlainTextResponse("\n".join(lines) + "\n")


@root_router.get("/sitemap.xml", include_in_schema=False)
async def sitemap(request: Request) -> Response:
    news_paths = []
    try:
        async with SessionLocal() as session:
            news_result = await session.execute(select(NewsArticle.slug).where(
                NewsArticle.status == "published",
                or_(NewsArticle.publish_at.is_(None), NewsArticle.publish_at <= datetime.now(timezone.utc))))
            news_paths = [f"/news/{slug}" for (slug,) in news_result.all()]
    except Exception:
        news_paths = []
    origin = str(request.base_url).rstrip("/")
    paths = ["/", "/news"] + [f"/games/{game.slug}" for game in GAMES] + news_paths
    urls = []
    for path in paths:
        alternates = "".join(
            f'<xhtml:link rel="alternate" hreflang="{code}" href="{origin}/{code}{path}"/>'
            for code in LANGUAGES
        )
        urls += [f"<url><loc>{origin}/{lang}{path}</loc>{alternates}</url>" for lang in LANGUAGES]
    body = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:xhtml="http://www.w3.org/1999/xhtml">' + "".join(urls) + "</urlset>"
    )
    return Response(body, media_type="application/xml")


def install_web(app: FastAPI) -> None:
    """Mount static files and the language-prefixed storefront routes on ``app``."""
    app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
    app.include_router(root_router)
    for lang in LANGUAGES:
        app.include_router(router, prefix=f"/{lang}", dependencies=[Depends(_language(lang))])
