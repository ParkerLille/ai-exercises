import pytest

from app.models.report import ReportRequest
from app.services.report_service import ReportService
from tests.fakes import FakeReportChain
from tests.test_scoring_service import make_question, record


def report_request() -> ReportRequest:
    return ReportRequest(
        quiz_id="quiz-1",
        topic="Python",
        questions=[
            make_question("q1", "single", ["A"], "变量"),
            make_question("q2", "multiple", ["A", "C"], "容器"),
            make_question("q3", "judge", ["B"], "类型"),
        ],
        answer_records=[
            record("q1", ["A"]),
            record("q2", ["A", "B"]),
            record("q3", ["B"]),
        ],
    )


@pytest.mark.asyncio
async def test_report_service_uses_deterministic_score_and_knowledge_points():
    chain = FakeReportChain(
        {
            "accuracy": 0,
            "mastered_points": ["模型猜测"],
            "weak_points": ["模型猜测"],
            "three_line_summary": ["总结一", "总结二", "总结三"],
            "advice": ["复习错题"],
            "share_quote": "持续复盘",
        }
    )
    result = await ReportService(chain).generate(report_request())

    assert result.accuracy == pytest.approx(66.67)
    assert result.mastered_points == ["变量", "类型"]
    assert result.weak_points == ["容器"]
    assert result.score_summary.correct_count == 2
    assert result.score_summary.xp == 40
    assert chain.values["score_summary"]["accuracy"] == pytest.approx(66.67)
    assert chain.values["mastered_points"] == ["变量", "类型"]


@pytest.mark.asyncio
async def test_report_service_hides_invalid_model_output():
    chain = FakeReportChain({"three_line_summary": ["不足三条"]})
    with pytest.raises(Exception) as exc_info:
        await ReportService(chain).generate(report_request())
    assert "不足三条" not in str(exc_info.value)


@pytest.mark.asyncio
async def test_report_service_marks_partially_missed_point_as_weak_only():
    request = report_request()
    request.questions[2].knowledge_point = "变量"
    request.answer_records[2].selected_answers = ["A"]
    chain = FakeReportChain(
        {
            "accuracy": 0,
            "mastered_points": [],
            "weak_points": [],
            "three_line_summary": ["总结一", "总结二", "总结三"],
            "advice": ["复习错题"],
            "share_quote": "持续复盘",
        }
    )

    result = await ReportService(chain).generate(request)

    assert "变量" not in result.mastered_points
    assert result.weak_points == ["变量", "容器"]
    assert chain.values["weak_points"] == ["变量", "容器"]


@pytest.mark.asyncio
async def test_report_service_keeps_mastered_point_once_in_first_seen_order():
    request = report_request()
    request.questions[1].knowledge_point = "变量"
    request.answer_records[1].selected_answers = ["A", "C"]
    chain = FakeReportChain(
        {
            "accuracy": 0,
            "mastered_points": [],
            "weak_points": [],
            "three_line_summary": ["总结一", "总结二", "总结三"],
            "advice": ["复习错题"],
            "share_quote": "持续复盘",
        }
    )

    result = await ReportService(chain).generate(request)

    assert result.mastered_points == ["变量", "类型"]
    assert result.weak_points == []
    assert chain.values["mastered_points"] == ["变量", "类型"]
