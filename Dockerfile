FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
# Build the storefront CSS (downloads the pinned, checksum-verified Tailwind CLI; removed afterwards).
RUN python scripts/build_css.py && rm -rf bin
EXPOSE 8000
# Render injects PORT. Apply database migrations before serving traffic so fresh deployments
# cannot start with a missing schema (including telegram_identities).
CMD ["sh", "-c", "if [ \"${RUN_MIGRATIONS_ON_START:-true}\" = \"true\" ]; then alembic upgrade head; fi; exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers"]
