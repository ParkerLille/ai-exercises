from typing import Any

from app.core.config import get_settings
from app.core.errors import AppError
from app.llm.openai_compatible_factory import create_chat_model
from app.llm.output_schemas import QuizOutput
from app.prompts.quiz_prompt import build_quiz_prompt


SUPPORTED_METHODS = {"json_schema", "function_calling", "json_mode"}


class QuizChain:
    def __init__(self, model: Any = None, method: str | None = None) -> None:
        configured_method = method or get_settings().llm_structured_output_method
        if configured_method not in SUPPORTED_METHODS:
            raise AppError(5001, "不支持的结构化输出方式", 500)
        chat_model = model or create_chat_model()
        self.structured_model = chat_model.with_structured_output(
            QuizOutput, method=configured_method
        )

    async def ainvoke(self, values: dict[str, Any]) -> QuizOutput:
        prompt = build_quiz_prompt(values["question_count"], values["difficulty"])
        messages = prompt.format_messages(user_input=values["user_input"])
        return await self.structured_model.ainvoke(messages)


def build_quiz_chain(llm: Any = None) -> QuizChain:
    return QuizChain(model=llm)
