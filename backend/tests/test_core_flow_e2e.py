from fastapi.testclient import TestClient

from app.api.v1.routes.quiz import get_quiz_service
from app.api.v1.routes.report import get_report_service
from app.main import app
from app.services.quiz_service import QuizService
from app.services.report_service import ReportService
from tests.fakes import FakeQuizChain, FakeReportChain
from tests.test_quiz_generation import quiz_payload


def test_core_flow_accuracy_changes_when_one_answer_changes():
    report_output = {
        "accuracy": 0,
        "mastered_points": [],
        "weak_points": [],
        "three_line_summary": ["总结一", "总结二", "总结三"],
        "advice": ["复习错题"],
        "share_quote": "持续复盘",
    }
    app.dependency_overrides[get_quiz_service] = lambda: QuizService(
        FakeQuizChain(quiz_payload(3)), set()
    )
    app.dependency_overrides[get_report_service] = lambda: ReportService(
        FakeReportChain(report_output)
    )

    try:
        client = TestClient(app)
        health = client.get("/api/v1/health")
        assert health.status_code == 200
        assert health.json()["data"] == {"status": "ok"}

        generated = client.post(
            "/api/v1/quiz/generate",
            json={"user_input": "Python 基础", "question_count": 3, "difficulty": "mixed"},
        )
        assert generated.status_code == 200
        quiz = generated.json()["data"]

        records = [
            {
                "question_id": question["id"],
                "selected_answers": question["answer"],
                "is_correct": True,
                "duration_ms": 1000,
            }
            for question in quiz["questions"]
        ]
        payload = {
            "quiz_id": quiz["quiz_id"],
            "topic": quiz["user_input"],
            "questions": quiz["questions"],
            "answer_records": records,
        }
        perfect = client.post("/api/v1/report/generate", json=payload)
        assert perfect.status_code == 200
        assert perfect.json()["data"]["accuracy"] == 100

        payload["answer_records"][0]["selected_answers"] = ["B"]
        payload["answer_records"][0]["is_correct"] = False
        changed = client.post("/api/v1/report/generate", json=payload)
        assert changed.status_code == 200
        assert changed.json()["data"]["accuracy"] == 66.67
    finally:
        app.dependency_overrides.clear()
