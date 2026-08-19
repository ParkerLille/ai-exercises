import logging

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.errors import AppError, register_error_handlers
from app.core.logging import register_logging


def make_logged_app() -> FastAPI:
    test_app = FastAPI()
    register_logging(test_app)
    register_error_handlers(test_app)

    @test_app.get("/ok")
    def ok() -> dict[str, str]:
        return {"status": "ok"}

    @test_app.get("/business-error")
    def business_error() -> None:
        raise AppError(4100, "业务失败", 400)

    @test_app.get("/unexpected-error")
    def unexpected_error() -> None:
        raise RuntimeError("internal secret")

    return test_app


def test_logging_middleware_records_completed_request(caplog):
    client = TestClient(make_logged_app())

    with caplog.at_level(logging.INFO, logger="app.request"):
        response = client.get("/ok")

    assert response.status_code == 200
    record = next(record for record in caplog.records if record.name == "app.request")
    assert record.message == "request_completed"
    assert record.method == "GET"
    assert record.path == "/ok"
    assert record.status_code == 200
    assert record.duration_ms >= 0


def test_error_handler_records_business_error_without_response_change(caplog):
    client = TestClient(make_logged_app())

    with caplog.at_level(logging.WARNING, logger="app.error"):
        response = client.get("/business-error")

    assert response.status_code == 400
    record = next(record for record in caplog.records if record.name == "app.error")
    assert record.message == "application_error"
    assert record.error_code == 4100
    assert record.status_code == 400


def test_logging_middleware_records_unexpected_error_without_leaking_details(caplog):
    client = TestClient(make_logged_app(), raise_server_exceptions=False)

    with caplog.at_level(logging.ERROR, logger="app.error"):
        response = client.get("/unexpected-error")

    assert response.status_code == 500
    record = next(record for record in caplog.records if record.name == "app.error")
    assert record.message == "unhandled_exception"
    assert record.exception_type == "RuntimeError"
    assert "internal secret" not in record.getMessage()
