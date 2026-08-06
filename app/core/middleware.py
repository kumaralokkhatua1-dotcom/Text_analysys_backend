import time

from fastapi import Request

from app.core.logger import logger


async def logging_middleware(request: Request, call_next):
    start_time = time.time()

    logger.info(
        "Request Started: %s %s",
        request.method,
        request.url.path,
    )

    response = await call_next(request)

    process_time = time.time() - start_time

    logger.info(
        "Request Completed: %s %s | Status=%s | Time=%.3fs",
        request.method,
        request.url.path,
        response.status_code,
        process_time,
    )

    return response
