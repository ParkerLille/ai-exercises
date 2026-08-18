import asyncio

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.errors import AppError
from app.llm.quiz_chain import QuizChain
from app.llm.output_schemas import QuizOutput
from app.main import app
from app.models.quiz import Option, Question
from app.services.quiz_service import QuizService


def make_question(question_type: str, index: int) -> dict:
    options = [{"key": "A", "text": "正确"}, {"key": "B", "text": "错误"}]
    answer = ["A"]
    if question_type == "multiple":
        options = options + [{"key": "C", "text": "补充"}]
        answer = ["A", "C"]
    if question_type == "single":
        options = options + [{"key": "C", "text": "其他"}]
    return {
        "id": f"q{index}",
        "type": question_type,
        "stem": "这是一道题目",
        "options": options,
        "answer": answer,
        "explanation": "这是解析",
        "knowledge_point": "基础知识",
        "difficulty": "easy",
    }


def quiz_payload(count: int) -> dict:
    types = {3: ["single", "multiple", "judge"], 4: ["single", "single", "multiple", "judge"], 5: ["single", "single", "single", "multiple", "judge"]}[count]
    return {"title": "测试题库", "summary": "测试摘要", "questions": [make_question(kind, i) for i, kind in enumerate(types, 1)]}


class FakeQuizChain:
    def __init__(self, result):
        self.result = result

    async def ainvoke(self, values):
        return self.result


@pytest.mark.parametrize("count", [3, 4, 5])
def test_service_accepts_supported_question_counts(count):
    service = QuizService(chain=FakeQuizChain(quiz_payload(count)), sensitive_words=set())
    result = asyncio.run(service.generate("  Python\n基础 ", count, "mixed"))
    assert len(result.questions) == count


def test_prompt_describes_requested_distribution_instead_of_fixed_five():
    from app.prompts.quiz_prompt import build_quiz_prompt

    messages = build_quiz_prompt(3, "easy").format_messages(user_input="Python")
    rendered = "\n".join(message.content for message in messages)
    assert "总数为 3" in rendered
    assert "1 道单选题" in rendered
    assert "3 道单选题" not in rendered


@pytest.mark.parametrize("method", ["json_schema", "function_calling", "json_mode"])
def test_quiz_chain_passes_structured_output_method_explicitly(method):
    class Model:
        def with_structured_output(self, schema, **kwargs):
            assert kwargs["method"] == method
            return FakeQuizChain(quiz_payload(3))

    QuizChain(model=Model(), method=method)


@pytest.mark.parametrize("result", [None, {}, {"title": "x", "summary": "y", "questions": []}])
def test_service_rejects_empty_or_bad_structured_output(result):
    service = QuizService(chain=FakeQuizChain(result), sensitive_words=set())
    with pytest.raises(AppError) as error:
        asyncio.run(service.generate("Python", 3, "mixed"))
    assert error.value.code == 4002


def test_service_rejects_business_invalid_question_distribution():
    payload = quiz_payload(3)
    payload["questions"][2] = make_question("single", 3)
    service = QuizService(chain=FakeQuizChain(payload), sensitive_words=set())
    with pytest.raises(AppError) as error:
        asyncio.run(service.generate("Python", 3, "mixed"))
    assert error.value.code == 4003


def test_model_factory_fails_explicitly_when_provider_config_is_missing():
    from app.llm.openai_compatible_factory import create_chat_model

    with pytest.raises(AppError) as error:
        create_chat_model(Settings(llm_api_key="", llm_quiz_model=""))
    assert error.value.code == 5001


def test_api_maps_validation_and_business_errors_without_leaking_provider_details():
    from app.api.v1.routes.quiz import get_quiz_service

    app.dependency_overrides[get_quiz_service] = lambda: QuizService(
        chain=FakeQuizChain(quiz_payload(3)), sensitive_words={"forbidden"}
    )
    client = TestClient(app)
    invalid = client.post("/api/v1/quiz/generate", json={"user_input": "x", "question_count": 2})
    assert invalid.status_code == 422
    blocked = client.post("/api/v1/quiz/generate", json={"user_input": "forbidden", "question_count": 3})
    assert blocked.status_code == 400
    assert blocked.json()["data"] is None
    app.dependency_overrides.clear()
