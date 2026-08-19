from dataclasses import dataclass

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.logging import ERROR_LOGGER


@dataclass(slots=True)
class AppError(Exception):
    code: int
    message: str
    status_code: int = 400


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def handle_app_error(request: Request, error: AppError) -> JSONResponse:
        ERROR_LOGGER.warning(
            "application_error",
            extra={
                "method": request.method,
                "path": request.url.path,
                "error_code": error.code,
                "status_code": error.status_code,
            },
        )
        return JSONResponse(
            status_code=error.status_code,
            content={"code": error.code, "message": error.message, "data": None},
        )

    @app.exception_handler(RequestValidationError)
    async def handle_request_validation(
        request: Request, _error: RequestValidationError
    ) -> JSONResponse:
        ERROR_LOGGER.warning(
            "request_validation_error",
            extra={
                "method": request.method,
                "path": request.url.path,
                "error_code": 4220,
                "status_code": 422,
            },
        )
        return JSONResponse(
            status_code=422,
            content={"code": 4220, "message": "请求参数校验失败", "data": None},
        )
