from fastapi.testclient import TestClient

from app.api.v1.routes.report import get_report_service
from app.main import app
from app.services.report_service import ReportService
from tests.fakes import FakeReportChain
from tests.test_report_service import report_request


def payload():
    return report_request().model_dump(mode="json")


def test_report_api_returns_unified_success_response():
    chain = FakeReportChain(
        {
            "accuracy": 1,
            "mastered_points": [],
            "weak_points": [],
            "three_line_summary": ["一", "二", "三"],
            "advice": ["复习"],
            "share_quote": "每天进步",
        }
    )
    app.dependency_overrides[get_report_service] = lambda: ReportService(chain)
    try:
        response = TestClient(app).post("/api/v1/report/generate", json=payload())
        assert response.status_code == 200
        body = response.json()
        assert body["code"] == 0
        assert body["data"]["accuracy"] == 66.67
        assert body["data"]["three_line_summary"] == ["一", "二", "三"]
        assert body["data"]["score_summary"]["coins"] == 10
    finally:
        app.dependency_overrides.clear()


def test_report_api_hides_provider_exception():
    class BrokenChain:
        async def ainvoke(self, _values):
            raise RuntimeError("vendor raw secret")

    app.dependency_overrides[get_report_service] = lambda: ReportService(BrokenChain())
    try:
        response = TestClient(app).post("/api/v1/report/generate", json=payload())
        assert response.status_code == 502
        assert response.json() == {
            "code": 5003,
            "message": "报告生成服务暂时不可用",
            "data": None,
        }
        assert "vendor raw secret" not in response.text
    finally:
        app.dependency_overrides.clear()
