import pytest

from app.models.quiz import AnswerRecord, Option, Question, Quiz
from app.models.report import Report, ScoreSummary
from app.services.learning_service import LearningService


def quiz():
    questions = [
        Question(id="q1", type="single", stem="one", options=[Option(key="A", text="yes"), Option(key="B", text="no")], answer=["A"], explanation="e", knowledge_point="p", difficulty="easy"),
        Question(id="q2", type="multiple", stem="two", options=[Option(key="A", text="yes"), Option(key="B", text="no"), Option(key="C", text="maybe")], answer=["A", "C"], explanation="e", knowledge_point="p2", difficulty="easy"),
        Question(id="q3", type="judge", stem="three", options=[Option(key="A", text="正确"), Option(key="B", text="错误")], answer=["A"], explanation="e", knowledge_point="p3", difficulty="easy"),
    ]
    return Quiz(quiz_id="q", title="title", summary="summary", user_input="topic", questions=questions)


@pytest.mark.asyncio
async def test_archive_recomputes_score_and_rewards_once():
    service = LearningService()
    records = [AnswerRecord(question_id="q1", selected_answers=["A"], is_correct=False, duration_ms=1), AnswerRecord(question_id="q2", selected_answers=["A"], is_correct=True, duration_ms=1), AnswerRecord(question_id="q3", selected_answers=["B"], is_correct=True, duration_ms=1)]
    report = Report(accuracy=0, mastered_points=[], weak_points=[], three_line_summary=["a", "b", "c"], advice=["d"], share_quote="q", score_summary=ScoreSummary(correct_count=0, total_count=3, accuracy=0, xp=0, coins=0))

    first = await service.archive("u1", "submission", quiz(), records, report)
    second = await service.archive("u1", "submission", quiz(), records, report)

    assert first.correct_count == 1
    assert first.status == "review"
    assert second.id == first.id
    assert service.users["u1"]["xp"] == 20


@pytest.mark.asyncio
async def test_user_summary_returns_zeroes_for_a_new_user():
    summary = await LearningService().user_summary("new-user")

    assert summary == {
        "total_attempts": 0,
        "total_questions": 0,
        "accuracy": 0,
        "xp": 0,
        "coins": 0,
        "streak_days": 0,
        "focus_minutes": 0,
        "badge_count": 0,
    }
