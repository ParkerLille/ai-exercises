from typing import Any

from pydantic import ValidationError

from app.core.errors import AppError
from app.models.report import Report, ReportContent, ReportRequest
from app.services.scoring_service import score_answers


class ReportService:
    def __init__(self, chain: Any | None) -> None:
        self.chain = chain

    async def generate(self, request: ReportRequest) -> Report:
        try:
            score = score_answers(request.questions, request.answer_records)
        except ValueError as error:
            raise AppError(4004, "答题记录不符合评分规则", 400) from error

        records_by_id = {
            record.question_id: record for record in request.answer_records
        }
        point_results: dict[str, list[bool]] = {}
        point_order: list[str] = []
        for question in request.questions:
            is_correct = (
                set(records_by_id[question.id].selected_answers)
                == set(question.answer)
            )
            if question.knowledge_point not in point_results:
                point_order.append(question.knowledge_point)
            point_results.setdefault(question.knowledge_point, []).append(is_correct)
        mastered_points = [
            point for point in point_order if all(point_results[point])
        ]
        weak_points = [
            point for point in point_order if not all(point_results[point])
        ]

        values = {
            "quiz_id": request.quiz_id,
            "topic": request.topic,
            "questions": [item.model_dump(mode="json") for item in request.questions],
            "answer_records": [
                item.model_dump(mode="json") for item in request.answer_records
            ],
            "score_summary": score.model_dump(mode="json"),
            "mastered_points": mastered_points,
            "weak_points": weak_points,
        }
        try:
            if self.chain is None:
                from app.llm.report_chain import build_report_chain

                self.chain = build_report_chain()
            raw_output = await self.chain.ainvoke(values)
        except AppError:
            raise
        except Exception as error:
            raise AppError(5003, "报告生成服务暂时不可用", 502) from error

        try:
            content = (
                raw_output
                if isinstance(raw_output, ReportContent)
                else ReportContent.model_validate(raw_output)
            )
            return Report(
                **content.model_dump(
                    exclude={"accuracy", "mastered_points", "weak_points"}
                ),
                accuracy=score.accuracy,
                mastered_points=mastered_points,
                weak_points=weak_points,
                score_summary=score,
            )
        except (ValidationError, TypeError, ValueError) as error:
            raise AppError(5004, "模型返回的报告结构无效", 502) from error
