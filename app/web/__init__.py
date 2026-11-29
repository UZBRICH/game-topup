"""Public storefront: Jinja2 pages, translations and static assets.

The storefront only renders interfaces. It never creates orders, takes payments or calls
suppliers; every backend dependency lives behind ``app.web.catalog`` and ``static/js/api.js``
and is listed in ``docs/FRONTEND_INTEGRATION.md``.
"""

from app.web.router import install_web

__all__ = ["install_web"]
