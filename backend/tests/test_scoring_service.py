import pytest

from app.models.quiz import AnswerRecord, Option, Question
from app.services.scoring_service import score_answers


def make_question(question_id: str, kind: str, answer: list[str], point: str) -> Question:
    options = [Option(key="A", text="正确"), Option(key="B", text="错误")]
    if kind != "judge":
        options = [Option(key=key, text=key) for key in ("A", "B", "C")]
    return Question(
        id=question_id,
        type=kind,
        stem=f"题目 {question_id}",
        options=options,
        answer=answer,
        explanation="解析",
        knowledge_point=point,
        difficulty="easy",
    )


def record(question_id: str, answers: list[str], claimed: bool = False) -> AnswerRecord:
    return AnswerRecord(
        question_id=question_id,
        selected_answers=answers,
        is_correct=claimed,
        duration_ms=100,
    )


def test_score_answers_recomputes_results_and_ignores_answer_order():
    questions = [
        make_question("q1", "single", ["A"], "基础"),
        make_question("q2", "multiple", ["A", "C"], "组合"),
        make_question("q3", "judge", ["B"], "边界"),
    ]

    result = score_answers(
        questions,
        [record("q3", ["B"]), record("q1", ["A"]), record("q2", ["C", "A"])],
    )

    assert result.correct_count == 3
    assert result.total_count == 3
    assert result.accuracy == 100
    assert result.xp == 60
    assert result.coins == 15


@pytest.mark.parametrize(
    "records",
    [
        [record("q1", ["A"]), record("q1", ["A"]), record("q3", ["B"])],
        [record("q1", ["A"]), record("q2", ["A", "C"])],
        [record("q1", ["A"]), record("q2", ["A", "C"]), record("qx", ["B"])],
    ],
)
def test_score_answers_rejects_duplicate_missing_and_unknown_ids(records):
    questions = [
        make_question("q1", "single", ["A"], "基础"),
        make_question("q2", "multiple", ["A", "C"], "组合"),
        make_question("q3", "judge", ["B"], "边界"),
    ]
    with pytest.raises(ValueError):
        score_answers(questions, records)
