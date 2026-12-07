# Frontend integration contracts

Status: **preview catalog, demo checkout and order tracking are implemented.** Telegram-verified website sign-in is available; email/password registration, live payments, supplier fulfillment and support submissions remain disabled.

The backend exposes health checks, Telegram Mini App account verification, and persisted demo-order creation/tracking. Demo orders use illustrative catalog prices and never trigger a payment, wallet debit, supplier request or real top-up.

## How the storefront is separated from the backend

| Boundary | File | Today |
| --- | --- | --- |
| Package catalog (server-side, per game page) | `app/web/catalog.py` `list_packages(slug)` | reads the shared illustrative catalog used by the Telegram bot and Mini App |
| Order and tracking (browser) | `app/web/static/js/api.js` | connected to `/api/demo/orders` and `/api/demo/orders/track`; all results are labelled demo |
| Feature switch | `app/web/site.py` `DEMO_MODE` | `True`: a site-wide banner explains that no payment or real top-up occurs |

Demo orders are persisted for preview and tracking only. The payment choice is recorded as a preference; it does not contact Click or Payme. Promo codes and support submissions remain unavailable. Website sign-in uses a short-lived Telegram code and a signed HttpOnly browser cookie; account-linked order history is not implemented yet.

## What the existing schema cannot yet support

Found by reading `app/models/entities.py` and `enums.py`:

1. **Guest checkout:** `orders.user_id` is non-nullable and `users.email` is optional. Guests need
   either a nullable `user_id` or an automatically created guest user, plus the contact
   (phone and/or email) stored on the order.
2. **Player identity:** orders have no place for the game account (Player ID, Zone ID, username,
   Player Tag). The set of required fields per game must come from the backend, not from
   `app/web/games.py`, which holds indicative values for display only.
3. **Translated catalog content:** `game_translations` only has `name`. `products.name` is one
   untranslated string, so Uzbek, Russian and English package names are impossible. Also missing:
   description, image, sort order, genre/category, a "requires" definition and a customer-facing
   availability flag.
4. **Public order lookup:** no order number or public token exists (primary keys are UUIDs). A
   short human-readable number or an unguessable tracking token is needed.
5. **Currency:** integer UZS everywhere. The storefront formats it itself, so the API should return
   integers and never pre-formatted strings.

## Contracts the storefront needs

All error responses should keep the existing envelope
`{"error": {"code", "message", "request_id"}}`. Machine-readable `code` values let the UI choose a
translated message; the UI will not display backend `message` text to customers.

### 1. Catalog (read-only, public, cacheable)

Needs, per active game:

```json
{
  "slug": "mobile-legends",
  "names": {"uz": "...", "ru": "...", "en": "..."},
  "genre": "moba",
  "account_fields": [
    {"name": "user_id", "required": true, "max_length": 20},
    {"name": "zone_id", "required": true, "max_length": 10}
  ],
  "packages": [
    {"id": "<uuid>", "names": {"uz": "...", "ru": "...", "en": "..."},
     "price_uzs": 45000, "available": true}
  ]
}
```

Question: do you want the field label text in the API, or only stable field names? (The UI
currently owns labels for `player_id`, `user_id`, `zone_id`, `username`, `player_tag`.)

### 2. Create order (guest or signed in)

Request: `{game, package_id, account: {<field>: <value>}, contact: {phone?, email?},
payment_method: "click" | "payme", promo_code?, language: "uz"|"ru"|"en"}` plus an
`Idempotency-Key` header. The UI deliberately **never sends a price**.

Response needs: order number, a way to track it later, order status, and where to send the
customer to pay (redirect URL or form fields) for the chosen provider.

Questions: provider redirect or embedded flow? What is the return URL, and does it carry the
order number? Which error codes exist (unavailable package, invalid account, promo rejected,
rate limited)?

### 3. Promo validation

`{code, package_id}` returns either `{valid: true, discount_uzs, total_uzs}` or an error code.
The UI will show the server's total and never compute discounts itself.

### 4. Player/account validation (optional)

If suppliers can verify a Player ID, a check before payment avoids wrong-account top-ups.
`docs/SECURITY.md` already mentions rate-limiting it. Needs: request, response (verified name or
a masked nickname), error codes.

### 5. Order tracking

Lookup by order number plus the contact given at checkout (or a tracking token). The response
should be customer-facing, not raw internal states:

```json
{"order_number": "...", "status": "awaiting_payment|processing|completed|failed|cancelled|refunded",
 "game": "...", "package": "...", "total_uzs": 45000, "updated_at": "..."}
```

Internal states `review_required` (order), `duplicate_capture_review` (payment) and
`unknown` (fulfillment) must not reach customers as-is. Please define the mapping
(for example, `review_required` shown as "processing" with a support hint).

### 6. Accounts (optional for customers)

Email/password registration and sign-in are not implemented. Website sign-in is available for an
existing phone-verified Telegram identity:

1. `POST /api/auth/telegram/start` creates a five-minute Redis challenge and returns a Telegram bot deep link.
2. The user opens the link; the bot confirms that the sender's Telegram ID is already linked to a phone-verified account, then sends a six-digit one-time code.
3. `POST /api/auth/telegram/verify` checks the challenge-bound code (maximum five attempts), consumes it once, and issues a signed HttpOnly session cookie.
4. `GET /api/auth/me` reports the current browser session; `POST /api/auth/logout` clears its cookie.

The session cookie uses `SESSION_COOKIE_NAME`, `SESSION_TTL_SECONDS`, `COOKIE_SECURE` and
`APP_SECRET_KEY`. Redis (`REDIS_URL`) is required for the temporary login challenge. The session
does not yet expose order history or authorize live checkout, payments or supplier actions.

### 7. Support messages

`{name, contact, order_number?, message}` from guests and signed-in users. Today
`support_tickets.user_id` is required, so guest tickets need a schema decision.

## Cross-cutting requests

- **Proxy headers and port on Render:** see [Render deployment configuration](#render-deployment-configuration).
- **`ALLOWED_HOSTS`** is enforced by Starlette `TrustedHostMiddleware`. Set it to a JSON list containing every public hostname (the `onrender.com` service hostname and any custom domain); requests with unlisted `Host` headers receive HTTP 400.
- **Rate limiting** for tracking, promo and player validation (all are guessable-input endpoints).
- **Logging:** player IDs and contact details should not be logged in clear text.
- **Publisher assets:** official logos and artwork are not included; tiles use brand-colour
  placeholders. The owner should supply licensed images before launch.

## Render deployment configuration

Scope: what the *Docker web service on Render* needs so the storefront works. Nothing here is applied
automatically; it is for whoever creates or edits the service. No `render.yaml` is committed.

### What was verified, and how

| Claim | Evidence |
| --- | --- |
| Render ends TLS at its edge and forwards plain HTTP to the container | Render docs, "Web services" tutorial |
| A web service must listen on `0.0.0.0:$PORT`; `PORT` defaults to `10000` and can be overridden with an environment variable | Render docs, "Web Services → Port binding" |
| If the app listens elsewhere, Render's port scan "will scan 10000 and find nothing" | Render tutorial, "Boot and port binding" |
| Uvicorn reads proxy headers by default (`--proxy-headers`), but only from addresses in `--forwarded-allow-ips`, which defaults to `$FORWARDED_ALLOW_IPS` or `127.0.0.1`; `*` trusts every sender | Uvicorn settings and source |
| From a sender that is not `127.0.0.1`, `X-Forwarded-Proto: https` is ignored by default and honoured with `FORWARDED_ALLOW_IPS=*` | Run locally against this app: canonical URL was `http://shop.example.com/en/` by default and `https://shop.example.com/en/` with `FORWARDED_ALLOW_IPS=*` |
| Render sets `X-Forwarded-Proto` | **Not confirmed in the Render documentation I found.** Check after the first deploy (below) |

### Service settings

| Setting | Value | Why |
| --- | --- | --- |
| Runtime | Docker, using the repository `Dockerfile` | The image builds the Tailwind CSS (downloads the pinned CLI from GitHub, so the build needs outbound internet) |
| Health check path | `/health` | Does not touch the database; `/health/ready` does |
| `PORT` | `8000` | The `Dockerfile` starts uvicorn on 8000, but Render expects `$PORT` (default 10000). Setting `PORT=8000` is the smallest fix and needs no code change |
| `FORWARDED_ALLOW_IPS` | `*` | Lets uvicorn use `X-Forwarded-Proto`, so canonical, `hreflang`, `og:url`, `sitemap.xml` and the `robots.txt` sitemap line use `https://` and the public host |
| `APP_ENV` | `production` | |
| `APP_SECRET_KEY` | a long random value (Render "Generate" is fine) | Required by `Settings` |
| `DATABASE_URL` | the Render Postgres *internal* URL, in the `postgresql+asyncpg://` form shown in `.env.example` | Render shows `postgresql://`; the scheme must be changed |
| `REDIS_URL` | the Render Key Value internal URL | Has a localhost default, which will not work on Render |
| `COOKIE_SECURE` | `true` | The site is HTTPS only |
| `ALLOWED_HOSTS` | JSON list, e.g. `["your-service.onrender.com","your-domain.uz"]` | Enforced on every request by `TrustedHostMiddleware`; include each hostname customers and Telegram use |

Optional alternative to `PORT=8000`: change the `Dockerfile` command to listen on `$PORT` (it must
be shell form, because exec form does not expand variables). That is a runtime change to a shared
file, so it is left to the backend owner.

### Why `FORWARDED_ALLOW_IPS=*` is acceptable here, and its limit

Render's documentation says the service is "not directly reachable via the public internet", so the
only sender is Render's proxy, whose address is not fixed. Listing one address would be fragile.
The storefront uses the headers only to build absolute URLs. **Do not use the client IP for
security decisions yet** (rate limiting, abuse checks). With `*`, uvicorn takes the first
`X-Forwarded-For` entry, and community reports describe Render appending to a value the client
supplied rather than replacing it, while Render staff said the first entry is the real client. Treat
that as unresolved until it is tested on the real service.

### Check after the first deploy

```bash
curl -s https://YOUR-HOST/en/ | grep -o 'rel="canonical" href="[^"]*"'
# expected: https://YOUR-HOST/en/
curl -s https://YOUR-HOST/robots.txt | grep Sitemap
# expected: Sitemap: https://YOUR-HOST/sitemap.xml
```

If either shows `http://`, Render is not sending `X-Forwarded-Proto` (or `FORWARDED_ALLOW_IPS` is not
set). In that case the fallback is a configured public base URL for these links, which needs a small
code change.

### CI coverage

`.github/workflows/frontend.yml` job `docker image` builds the repository `Dockerfile` (base image
`python:3.12-slim`), checks the interpreter is 3.12, checks the Tailwind CSS exists inside the image
and the CLI binary was removed, then starts the container and requests `/health`, `/uz/` and the
stylesheet. It does not test Render itself.

## Shared files touched by the storefront

`app/main.py` (two lines: import and `install_web(app)`), `Dockerfile` (CSS build step) and `.dockerignore`.
Everything else is new files under `app/web/`, `scripts/`, `tests/test_web_*.py`, `docs/`.
