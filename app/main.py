from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.health import router as health_router
from app.core.errors import install_error_handlers
from app.core.logging import configure_logging
from app.web import install_web

@asynccontextmanager
async def lifespan(_: FastAPI):
    configure_logging()
    yield

app=FastAPI(title='Game Top-Up API',version='0.1.0',lifespan=lifespan)
install_error_handlers(app)
app.include_router(health_router)
install_web(app)
