import pytest

from app.prompts.quiz_prompt import build_quiz_prompt, question_distribution


@pytest.mark.parametrize(
    ("count", "distribution"),
    [(3, (1, 1, 1)), (4, (2, 1, 1)), (5, (3, 1, 1))],
)
def test_prompt_contains_dynamic_question_distribution(count, distribution):
    messages = build_quiz_prompt(count, "medium").format_messages(user_input="Python")
    rendered = "\n".join(message.content for message in messages)
    single, multiple, judge = distribution
    assert f"总数为 {count}" in rendered
    assert f"{single} 道单选题" in rendered
    assert f"{multiple} 道多选题" in rendered
    assert f"{judge} 道判断题" in rendered
    assert "只输出符合指定 schema 的 JSON" in rendered
    assert "{user_input}" not in rendered


def test_prompt_rejects_unsupported_question_count():
    with pytest.raises(ValueError):
        question_distribution(2)


def test_quiz_prompt_contains_complete_json_contract():
    messages = build_quiz_prompt(3, "easy").format_messages(user_input="Python")
    rendered = "\n".join(message.content for message in messages)

    assert '"title"' in rendered
    assert '"summary"' in rendered
    assert '"questions"' in rendered
    assert '"id": "q1"' in rendered
    assert '"options":' in rendered
    assert '"key": "A"' in rendered
    assert '"text": "[]"' in rendered
    assert '"answer": ["A"]' in rendered
