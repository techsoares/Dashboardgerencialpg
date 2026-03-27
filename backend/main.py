import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.routes.admin import router as admin_router
from backend.api.routes.auth import router as auth_router
from backend.api.routes.issues import router as issues_router
from backend.core.config import settings
from backend.core.database import Base, engine

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup hook: ensure tables exist when DATABASE_URL is configured."""
    if engine is not None:
        try:
            from backend.models.base import JiraIssue  # noqa: F401

            Base.metadata.create_all(bind=engine)
            logger.info("Database tables ensured.")
        except Exception:
            logger.exception("Database init failed. Starting API without DB readiness.")
    else:
        logger.warning("DATABASE_URL not set, skipping table creation.")
    yield


app = FastAPI(
    title="PGMais Dashboard API",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(issues_router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("backend.main:app", host="0.0.0.0", port=9090, reload=True)
