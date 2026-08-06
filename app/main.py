import platform
import time
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.batch import router as batch_router
from app.core.exception_handler import register_exception_handlers
from app.core.exceptions import (general_exception_handler,
                                 http_exception_handler)
from app.core.logger import logger
from app.core.logging_config import setup_logging
from app.db.session import get_db
from app.middleware.logging import LoggingMiddleware

# Store application start time
START_TIME = time.time()


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()

    logger.info("=" * 60)
    logger.info("Starting Text Analysis API...")
    logger.info("=" * 60)

    yield

    logger.info("=" * 60)
    logger.info("Shutting down Text Analysis API...")
    logger.info("=" * 60)


app = FastAPI(
    title="Text Analysis API",
    version="1.0.0",
    lifespan=lifespan,
)

# Register Middleware
app.add_middleware(LoggingMiddleware)

# Register Exception Handlers
register_exception_handlers(app)

app.add_exception_handler(
    HTTPException,
    http_exception_handler,
)

app.add_exception_handler(
    Exception,
    general_exception_handler,
)

# Register Routers
app.include_router(batch_router)


@app.get("/")
async def root():
    return {"message": "Text Analysis API is running."}


@app.get("/health")
async def health_check(
    db: AsyncSession = Depends(get_db),
):
    try:
        await db.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected",
            "service": "text-analysis-api",
        }

    except Exception:
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "database": "disconnected",
                "service": "text-analysis-api",
            },
        )


@app.get("/ready")
async def readiness_check():
    return {
        "status": "ready",
    }


@app.get("/metrics")
async def metrics():
    uptime = int(time.time() - START_TIME)

    return {
        "service": "text-analysis-api",
        "version": "1.0.0",
        "status": "running",
        "uptime_seconds": uptime,
        "python_version": platform.python_version(),
    }
