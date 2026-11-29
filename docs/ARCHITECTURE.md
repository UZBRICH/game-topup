# Architecture

Modular monolith with web, bot and worker processes. The Telegram bot is a thin client of the authenticated HTTP API. Web and worker share service modules and PostgreSQL. Redis is used for queues and rate limits. Provider adapters must not access the database. No external integration is enabled in this phase.
