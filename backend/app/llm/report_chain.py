import json
from typing import Any

from app.core.config import get_settings
from app.core.errors import AppError
from app.llm.openai_compatible_factory import create_report_chat_model
from app.models.report import ReportContent
from app.prompts.report_prompt import build_report_prompt


SUPPORTED_METHODS = {"json_schema", "function_calling", "json_mode"}


class ReportChain:
    def __init__(self, model: Any = None, method: str | None = None) -> None:
        configured_method = method or get_settings().llm_structured_output_method
        if configured_method not in SUPPORTED_METHODS:
            raise AppError(5001, "不支持的结构化输出方式", 500)
        chat_model = model or create_report_chat_model()
        self.structured_model = chat_model.with_structured_output(
            ReportContent, method=configured_method
        )

    async def ainvoke(self, values: dict[str, Any]) -> ReportContent:
        prompt = build_report_prompt()
        messages = prompt.format_messages(
            topic=values["topic"],
            questions_json=json.dumps(values["questions"], ensure_ascii=False),
            answer_records_json=json.dumps(
                values["answer_records"], ensure_ascii=False
            ),
            score_summary_json=json.dumps(
                values["score_summary"], ensure_ascii=False
            ),
            mastered_points_json=json.dumps(
                values["mastered_points"], ensure_ascii=False
            ),
            weak_points_json=json.dumps(values["weak_points"], ensure_ascii=False),
        )
        return await self.structured_model.ainvoke(messages)


def build_report_chain(llm: Any = None) -> ReportChain:
    return ReportChain(model=llm)
