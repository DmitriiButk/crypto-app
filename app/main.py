from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI

from app.api import router
from app.database import get_engine, Base


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Управление жизненным циклом приложения."""
    Base.metadata.create_all(bind=get_engine())
    yield


app = FastAPI(
    title="Crypto Price Tracker",
    description="API for tracking cryptocurrency prices from Deribit exchange",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(router)


@app.get("/health")
def health_check() -> dict[str, str]:
    """Эндпоинт проверки работоспособности сервиса."""
    return {"status": "healthy"}
