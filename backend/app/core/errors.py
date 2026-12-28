import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger("app.errors")


def error_response(status_code: int, message: str, details=None, headers=None):
    """Build the same error shape for every failure."""
    return JSONResponse(
        status_code=status_code,
        content={"success": False, "message": message, "details": details},
        headers=headers,
    )


async def http_error_handler(request: Request, exc: StarletteHTTPException):
    """Errors such as 404 Not Found or 401 Unauthorized."""
    return error_response(exc.status_code, str(exc.detail), headers=exc.headers)


async def validation_error_handler(request: Request, exc: RequestValidationError):
    """The request data does not match the expected shape."""
    # Leave out the submitted values, which could include passwords
    details = [
        {"field": ".".join(str(part) for part in e["loc"]), "error": e["msg"]}
        for e in exc.errors()
    ]
    return error_response(422, "Validation failed", details)

class ServiceError(Exception):
    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        self.message = message


async def service_error_handler(request: Request, exc: ServiceError):
    return error_response(exc.status_code, exc.message)
async def unexpected_error_handler(request: Request, exc: Exception):
    """Any bug we did not anticipate."""
    logger.error("Unhandled error on %s", request.url.path, exc_info=exc)
    return error_response(500, "Internal server error")


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(ServiceError, service_error_handler)
    app.add_exception_handler(StarletteHTTPException, http_error_handler)
    app.add_exception_handler(RequestValidationError, validation_error_handler)
    app.add_exception_handler(Exception, unexpected_error_handler)