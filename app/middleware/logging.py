import time

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.logger import logger


class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.perf_counter()

        response = await call_next(request)

        process_time = (time.perf_counter() - start_time) * 1000

        logger.info(
            "%s %s | Status: %s | Time: %.2f ms | Client: %s",
            request.method,
            request.url.path,
            response.status_code,
            process_time,
            request.client.host if request.client else "Unknown",
        )

        return response
