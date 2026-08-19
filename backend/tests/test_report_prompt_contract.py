import pytest

from app.core.errors import AppError
from app.llm.report_chain import ReportChain
from app.prompts.report_prompt import build_report_prompt


class FakeModel:
    def __init__(self):
        self.schema = None
        self.method = None

    def with_structured_output(self, schema, method):
        self.schema = schema
        self.method = method
        return self


def test_report_prompt_contains_grounded_report_requirements():
    messages = build_report_prompt().format_messages(
        topic="Python",
        questions_json="[]",
        answer_records_json="[]",
        score_summary_json='{"accuracy": 100}',
        mastered_points_json='["变量"]',
        weak_points_json="[]",
    )
    rendered = "\n".join(message.content for message in messages)
    assert "恰好三条" in rendered
    assert "统计结果" in rendered
    assert "知识点" in rendered


def test_report_prompt_contains_complete_json_contract():
    messages = build_report_prompt().format_messages(
        topic="Python",
        questions_json="[]",
        answer_records_json="[]",
        score_summary_json='{"accuracy": 100}',
        mastered_points_json='["变量"]',
        weak_points_json="[]",
    )
    rendered = "\n".join(message.content for message in messages)

    assert '"accuracy"' in rendered
    assert '"mastered_points"' in rendered
    assert '"weak_points"' in rendered
    assert '"three_line_summary"' in rendered
    assert '"advice"' in rendered
    assert '"share_quote"' in rendered


def test_report_chain_uses_deepseek_json_mode_structured_output():
    model = FakeModel()
    ReportChain(model=model)
    assert model.method == "json_mode"


def test_report_chain_rejects_unsupported_method_without_fallback():
    with pytest.raises(AppError):
        ReportChain(model=FakeModel(), method="auto")
