import pytest
from pydantic import ValidationError

from app.models.quiz import (
    AnswerRecord,
    Option,
    Question,
    Quiz,
    QuizRequest,
    validate_quiz_rules,
)


def make_question(question_type="single", answer=None, options=None, index=1):
    options = options or [Option(key="A", text="选项 A"), Option(key="B", text="选项 B")]
    answer = answer or ["A"]
    return Question(
        id=f"q{index}",
        type=question_type,
        stem="这是一道题目",
        options=options,
        answer=answer,
        explanation="这是题目解析",
        knowledge_point="知识点",
        difficulty="easy",
    )


def test_quiz_request_has_expected_defaults_and_bounds():
    request = QuizRequest(user_input="学习 Python")

    assert request.question_count == 5
    assert request.difficulty == "mixed"
    with pytest.raises(ValidationError):
        QuizRequest(user_input="学习 Python", question_count=2)


def test_question_rejects_duplicate_option_keys_and_unknown_answers():
    with pytest.raises(ValidationError):
        make_question(options=[Option(key="A", text="一"), Option(key="A", text="二")])
    with pytest.raises(ValidationError):
        make_question(answer=["C"])


@pytest.mark.parametrize(
    ("model", "kwargs"),
    [
        (QuizRequest, {"user_input": "a" * 2001}),
        (Option, {"key": "A", "text": "a" * 201}),
    ],
)
def test_models_enforce_text_length_limits(model, kwargs):
    with pytest.raises(ValidationError):
        model(**kwargs)


def test_question_enforces_field_length_limits():
    with pytest.raises(ValidationError):
        make_question().model_copy(update={"stem": "a" * 501}, deep=True).__class__(
            **make_question().model_dump() | {"stem": "a" * 501}
        )


def test_question_requires_valid_answer_shape_for_each_type():
    with pytest.raises(ValidationError):
        make_question(question_type="single", answer=["A", "B"])
    with pytest.raises(ValidationError):
        make_question(question_type="multiple", answer=["A"])
    with pytest.raises(ValidationError):
        make_question(question_type="judge", answer=["A"], options=[Option(key="A", text="正确")])


def test_judge_question_requires_true_false_options():
    with pytest.raises(ValidationError):
        make_question(
            question_type="judge",
            options=[Option(key="A", text="是"), Option(key="B", text="否")],
        )


def test_validate_quiz_rules_checks_count_and_type_coverage():
    quiz = Quiz(
        quiz_id="quiz-1",
        title="Python 入门",
        summary="基础题库",
        source_type="text",
        user_input="学习 Python",
        questions=[make_question(index=i) for i in range(1, 4)],
    )

    with pytest.raises(ValueError, match="题量"):
        validate_quiz_rules(quiz, expected_count=5)

    quiz.questions[1] = make_question("multiple", answer=["A", "B"], index=2)
    quiz.questions[2] = make_question("judge", answer=["A"], options=[Option(key="A", text="正确"), Option(key="B", text="错误")], index=3)
    validate_quiz_rules(quiz, expected_count=3)


def test_validate_quiz_rules_rejects_missing_type_and_duplicate_question_id():
    quiz = Quiz(
        quiz_id="quiz-1",
        title="Python 入门",
        summary="基础题库",
        source_type="text",
        user_input="学习 Python",
        questions=[make_question(index=i) for i in range(1, 4)],
    )
    with pytest.raises(ValueError, match="题型"):
        validate_quiz_rules(quiz, expected_count=3)

    quiz.questions = [
        make_question("single", index=1),
        make_question("multiple", answer=["A", "B"], index=1),
        make_question(
            "judge",
            options=[Option(key="A", text="正确"), Option(key="B", text="错误")],
            index=3,
        ),
    ]
    with pytest.raises(ValueError, match="编号"):
        validate_quiz_rules(quiz, expected_count=3)


def test_answer_record_validates_selected_answers_and_duration():
    record = AnswerRecord(question_id="q1", selected_answers=["A"], is_correct=True, duration_ms=100)
    assert record.duration_ms == 100
    with pytest.raises(ValidationError):
        AnswerRecord(question_id="q1", selected_answers=[], is_correct=True, duration_ms=100)
    with pytest.raises(ValidationError):
        AnswerRecord(question_id="q1", selected_answers=["A"], is_correct=True, duration_ms=-1)
