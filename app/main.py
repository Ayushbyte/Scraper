from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes_ingest import router as ingest_router
from app.api.routes_jobs import router as jobs_router
from app.core.logging import get_logger
from app.storage.filesystem import ensure_storage_dirs

logger = get_logger("app.main")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    ensure_storage_dirs()
    logger.info("Storage initialized")
    yield


app = FastAPI(title="Multi-Input Ingestion API", version="1.0.0", lifespan=lifespan)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(ingest_router)
app.include_router(jobs_router)

