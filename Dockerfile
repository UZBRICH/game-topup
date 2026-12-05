FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
# Build the storefront CSS (downloads the pinned, checksum-verified Tailwind CLI; removed afterwards).
RUN python scripts/build_css.py && rm -rf bin
EXPOSE 8000
# Apply versioned schema changes before serving traffic. PORT is supplied by Render.
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
