import asyncio

import pytest

from app.core.errors import AppError
from app.services.quiz_service import QuizService
from tests.test_quiz_generation import make_question, quiz_payload
from tests.fakes import FakeQuizChain


def test_service_cleans_input_and_passes_generation_parameters_to_chain():
    chain = FakeQuizChain(quiz_payload(3))
    quiz = asyncio.run(QuizService(chain, set()).generate("  Python\n基础 ", 3, "easy"))
    assert quiz.user_input == "Python 基础"
    assert chain.values == {
        "user_input": "Python 基础",
        "question_count": 3,
        "difficulty": "easy",
    }


@pytest.mark.parametrize("result", [None, {}, {"title": "x", "summary": "y", "questions": []}])
def test_service_maps_malformed_structured_output(result):
    with pytest.raises(AppError) as error:
        asyncio.run(QuizService(FakeQuizChain(result), set()).generate("Python", 3, "mixed"))
    assert error.value.code == 4002
    assert error.value.status_code == 502


def test_service_maps_provider_exception_without_exposing_details():
    class BrokenChain:
        async def ainvoke(self, _values):
            raise RuntimeError("provider secret response")

    with pytest.raises(AppError) as error:
        asyncio.run(QuizService(BrokenChain(), set()).generate("Python", 3, "mixed"))
    assert error.value.code == 5002
    assert "provider secret" not in error.value.message


def test_service_maps_blocked_content_without_echoing_sensitive_word():
    with pytest.raises(AppError) as error:
        asyncio.run(QuizService(FakeQuizChain(quiz_payload(3)), {"forbidden"}).generate("forbidden", 3, "mixed"))
    assert error.value.code == 4001
    assert "forbidden" not in error.value.message


def test_service_rejects_invalid_type_ratio():
    payload = quiz_payload(3)
    payload["questions"][2] = make_question("single", 3)
    with pytest.raises(AppError) as error:
        asyncio.run(QuizService(FakeQuizChain(payload), set()).generate("Python", 3, "mixed"))
    assert error.value.code == 4003
