from fastapi import Request, status
from fastapi.responses import JSONResponse

from app.core.logger import logger


async def http_exception_handler(
    request: Request,
    exc: Exception,
):
    logger.warning(
        "HTTP %s - %s - %s",
        getattr(exc, "status_code", 500),
        request.url.path,
        getattr(exc, "detail", "Unknown error"),
    )

    return JSONResponse(
        status_code=getattr(
            exc,
            "status_code",
            status.HTTP_500_INTERNAL_SERVER_ERROR,
        ),
        content={
            "error": getattr(
                exc,
                "detail",
                "Internal server error",
            ),
        },
    )


async def general_exception_handler(
    request: Request,
    exc: Exception,
):
    logger.exception(
        "Unhandled exception occurred while processing %s",
        request.url.path,
    )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal server error",
        },
    )