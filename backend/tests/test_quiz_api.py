from fastapi.testclient import TestClient

from app.api.v1.routes.quiz import get_quiz_service
from app.main import app
from app.services.quiz_service import QuizService
from tests.fakes import FakeQuizChain
from tests.test_quiz_generation import quiz_payload


def test_quiz_api_returns_unified_success_response():
    app.dependency_overrides[get_quiz_service] = lambda: QuizService(
        FakeQuizChain(quiz_payload(3)), set()
    )
    try:
        response = TestClient(app).post(
            "/api/v1/quiz/generate",
            json={"user_input": "Python", "question_count": 3},
        )
        assert response.status_code == 200
        assert response.json()["code"] == 0
        assert response.json()["data"]["user_input"] == "Python"
    finally:
        app.dependency_overrides.clear()


def test_quiz_api_returns_422_for_invalid_request():
    response = TestClient(app).post(
        "/api/v1/quiz/generate", json={"user_input": "Python", "question_count": 2}
    )
    assert response.status_code == 422
    assert response.json() == {"code": 4220, "message": "请求参数校验失败", "data": None}


def test_quiz_api_hides_provider_exception():
    class BrokenChain:
        async def ainvoke(self, _values):
            raise RuntimeError("vendor raw secret")

    app.dependency_overrides[get_quiz_service] = lambda: QuizService(BrokenChain(), set())
    try:
        response = TestClient(app).post(
            "/api/v1/quiz/generate", json={"user_input": "Python", "question_count": 3}
        )
        assert response.status_code == 502
        assert response.json() == {
            "code": 5002,
            "message": "题目生成服务暂时不可用",
            "data": None,
        }
        assert "vendor raw secret" not in response.text
    finally:
        app.dependency_overrides.clear()
