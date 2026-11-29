# Security baseline

Secrets are environment-only and excluded from Git. Passwords use Argon2id. Cookie-authenticated mutations require CSRF protection before production. Webhooks must be verified against raw request bytes. Admin actions require RBAC and immutable audit logs. Rate-limit login, player validation and order creation. Do not enable live payment or supplier calls in development.
