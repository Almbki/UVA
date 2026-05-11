"""Global exception handler registration for FastAPI."""

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.utils.response import error


async def _generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Catch-all handler that wraps unexpected errors in the Result format."""
    return JSONResponse(
        status_code=500,
        content=error(message=f"服务器内部错误: {exc}"),
    )


async def _validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Handle Pydantic / request validation errors."""
    errors = exc.errors()
    # Flatten into a readable message
    details = []
    for err in errors:
        loc = " -> ".join(str(l) for l in err.get("loc", []))
        msg = err.get("msg", "")
        details.append(f"{loc}: {msg}")
    message = "请求参数校验失败: " + "; ".join(details)
    return JSONResponse(
        status_code=422,
        content=error(message=message, code=422),
    )


async def _http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Handle HTTPException (e.g. 401, 403, 404) in the Result format."""
    return JSONResponse(
        status_code=exc.status_code,
        content=error(message=str(exc.detail), code=exc.status_code),
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Register all global exception handlers on the FastAPI app."""
    app.add_exception_handler(Exception, _generic_exception_handler)
    app.add_exception_handler(RequestValidationError, _validation_exception_handler)
    app.add_exception_handler(HTTPException, _http_exception_handler)
