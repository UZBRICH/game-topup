# Security review — Game Top-Up

Review scope: the current preview storefront, Telegram login, private order history, operator APIs, support inbox, demo catalogue price editor, and aggregate analytics. This is a code review checklist, not a penetration test or a security certification.

## Controls already present

- Website sessions are signed with HMAC and include an expiry.
- Account access requires a Telegram identity with a verified phone number.
- Operator promotion requires both configured owner identifiers to match: verified phone number and Telegram username.
- Operator API routes use the operator authorization dependency.
- Customer order history is queried using the authenticated server-side user ID. Public order-number/contact lookup is retired.
- Customer support tickets and messages are scoped to the authenticated user. Related demo orders are only attached after checking ownership.
- Support creation and customer replies have per-account rate limits.
- Preview demo order creation has a short-window repeat guard: guest orders are limited per supplied phone/email contact, and signed-in orders per account.
- Telegram website sign-in challenges expire, are single-use, and limit incorrect code attempts.
- Telegram Mini App identity is accepted only after validating Telegram-signed initData.
- The webhook checks Telegram's configured secret token before processing updates.
- `TrustedHostMiddleware` rejects unlisted Host headers using the configured `ALLOWED_HOSTS` list.
- Browser-originated API mutations reject mismatched Origin hosts/schemes and cross-site Fetch Metadata requests. API responses use Cache-Control: private, no-store.
- Operator actions for order status, support replies/status, and demo price changes are written to the immutable admin audit log.
- The storefront sends a restrictive Content Security Policy and standard security headers.
- Dynamic customer and operator content is rendered with DOM text nodes rather than HTML string injection.

## Items to verify before production

1. **Cookie configuration:** set secure cookies in production, use HTTPS only, and verify HttpOnly, Secure, and an appropriate SameSite policy on every authentication cookie.
2. **CSRF verification:** exercise every cookie-authenticated mutation from a hostile origin, including a sibling subdomain and requests with missing Origin headers. The current middleware permits non-browser clients that omit both Origin and Fetch Metadata; add an explicit CSRF token if a supported browser flow cannot reliably send these headers.
3. **Session revocation:** the signed session is stateless; a copied token can remain valid until expiry. Decide whether production needs server-side revocation or shorter session lifetimes.
4. **Rate limiting:** Telegram login, support activity, and preview demo-order repeats have application-level limits. The demo-order contact guard is not a robust IP-level abuse barrier and is not atomic under concurrent requests; use an atomic shared rate limiter and verify trusted client-IP handling before any public production checkout, promo, or payment endpoint is exposed.
5. **Host and proxy configuration:** `ALLOWED_HOSTS` is enforced by `TrustedHostMiddleware`; verify it includes the Render service hostname and every custom domain. Configure forwarded headers only for trusted Render proxies. Do not trust arbitrary client-supplied forwarding headers.
6. **Secrets:** keep bot tokens, database credentials, webhook secrets, payment credentials, and the application signing key in Render environment variables. Rotate any secret that has ever been committed or shared.
7. **Data retention:** define retention and deletion rules for phone numbers, email addresses, player IDs, support messages, and audit records. Keep sensitive values out of application logs.
8. **Database operations:** confirm automated backups, restore testing, least-privilege database credentials, and migration rollback procedures.
9. **Monitoring:** alert on repeated authentication failures, unexpected admin actions, webhook failures, migration failures, and unusual order creation.

## Explicitly out of scope

- No live payment processing, refund execution, supplier API calls, or real game-account fulfilment is enabled by this preview release.
- No external penetration test, formal threat model, or legal/privacy compliance review has been performed.

Do not treat this review as approval to enable real payments. Complete the production verification items and the launch checklist first.
