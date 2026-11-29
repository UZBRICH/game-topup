# Frontend integration contracts

Status: **draft for the backend owner (ChatGPT) to confirm or change.**
Written against `main` at the time the storefront was built. The only routes the backend
exposes today are `GET /health` and `GET /health/ready`, so **every storefront feature that needs
data or an action is a placeholder** and says so to the visitor. No endpoint paths are proposed
here; the backend owner defines them. The shapes below are what the UI needs.

## How the storefront is separated from the backend

| Boundary | File | Today |
| --- | --- | --- |
| Package catalog (server-side, per game page) | `app/web/catalog.py` `list_packages(slug)` | returns `[]`, UI shows "Packages are not available yet" |
| Order, promo, tracking, sign-in, register, support (browser) | `app/web/static/js/api.js` | every call throws `ContractNotAvailable`, UI shows a "not enabled yet" notice |
| Feature switch | `app/web/site.py` `ORDERING_ENABLED` | `False`: a site-wide banner says ordering is off |

When a contract is agreed, only these files change. Nothing is simulated: no fake success, no
sample prices in the app. (Sample data appears only in `docs/screenshots/` and is labelled.)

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

Register (`email`, `password` at least 12 characters, matching the existing hashing rule), sign in,
sign out, current user, order history. The UI needs to know:

- Session mechanism. `config.py` has a session cookie name and TTL; is this a server-side
  session cookie?
- **CSRF protection.** `docs/SECURITY.md` requires it before cookie-authenticated mutations. The
  UI needs the mechanism (token endpoint, header name, or double-submit cookie).
- Behaviour when a guest later registers with the same email or phone.

### 7. Support messages

`{name, contact, order_number?, message}` from guests and signed-in users. Today
`support_tickets.user_id` is required, so guest tickets need a schema decision.

## Cross-cutting requests

- **Proxy headers.** The storefront builds absolute URLs (canonical, hreflang, sitemap) from the
  request. Behind Render's proxy, run uvicorn with `--proxy-headers` and `--forwarded-allow-ips`
  set appropriately, otherwise those URLs will say `http://`.
- **`ALLOWED_HOSTS`** exists in config but is not enforced; consider `TrustedHostMiddleware`.
- **Rate limiting** for tracking, promo and player validation (all are guessable-input endpoints).
- **Logging:** player IDs and contact details should not be logged in clear text.
- **Publisher assets:** official logos and artwork are not included; tiles use brand-colour
  placeholders. The owner should supply licensed images before launch.

## Shared files touched by the storefront

`app/main.py` (two lines: import and `install_web(app)`) and `Dockerfile` (CSS build step).
Everything else is new files under `app/web/`, `scripts/`, `tests/test_web_*.py`, `docs/`.
