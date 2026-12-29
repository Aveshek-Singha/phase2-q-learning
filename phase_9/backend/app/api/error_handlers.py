import logging

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

logger = logging.getLogger(__name__)


async def handle_storage(request: Request, error: Exception) -> JSONResponse:
    logger.error("storage.failed error=%s", type(error).__name__)
    return JSONResponse({"detail": "Storage unavailable"}, status_code=503)


async def handle_validation(
    request: Request, error: Exception
) -> JSONResponse:
    logger.warning("request.invalid")
    return JSONResponse(
        {"detail": "Invalid item or parameters"}, status_code=422
    )


HANDLERS = {
    SQLAlchemyError: handle_storage,
    RequestValidationError: handle_validation,
}
