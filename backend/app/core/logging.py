import logging
import time

from fastapi import FastAPI, Request
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import Response


REQUEST_LOGGER = logging.getLogger("app.request")
ERROR_LOGGER = logging.getLogger("app.error")


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        started_at = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception as error:
            ERROR_LOGGER.exception(
                "unhandled_exception",
                extra={
                    "method": request.method,
                    "path": request.url.path,
                    "exception_type": type(error).__name__,
                },
            )
            raise

        REQUEST_LOGGER.info(
            "request_completed",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": round((time.perf_counter() - started_at) * 1000, 2),
            },
        )
        return response


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )


def register_logging(app: FastAPI) -> None:
    configure_logging()
    app.add_middleware(RequestLoggingMiddleware)
