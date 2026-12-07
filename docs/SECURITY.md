# Security baseline

Secrets are environment-only and excluded from Git. Passwords use Argon2id. Browser-originated API mutations are checked against the request host and scheme, and cross-site Fetch Metadata requests are rejected; non-browser clients without browser origin headers remain supported. Webhooks must be verified against raw request bytes. Admin actions require RBAC and immutable audit logs. Rate-limit login, player validation and order creation. Preview demo orders also have per-contact and per-account repeat limits. Do not enable live payment or supplier calls in development.
