import os

# Set required local test settings before application modules are imported.
os.environ.setdefault('APP_ENV','test')
os.environ.setdefault('APP_SECRET_KEY','test-only-secret-key-not-for-production')
os.environ.setdefault('DATABASE_URL','postgresql+asyncpg://test:test@localhost/test_db')
os.environ.setdefault('REDIS_URL','redis://localhost:6379/15')
