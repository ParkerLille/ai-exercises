from pydantic import BaseModel, Field, field_validator

from app.models.quiz import AnswerRecord, Question


class ReportRequest(BaseModel):
    quiz_id: str = Field(min_length=1, max_length=64)
    topic: str = Field(min_length=1, max_length=2000)
    questions: list[Question] = Field(min_length=1, max_length=100)
    answer_records: list[AnswerRecord] = Field(min_length=1, max_length=100)

    @field_validator("quiz_id", "topic")
    @classmethod
    def validate_non_whitespace_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("字段不能为空")
        return value


class ScoreSummary(BaseModel):
    correct_count: int = Field(ge=0)
    total_count: int = Field(gt=0)
    accuracy: float = Field(ge=0, le=100)
    xp: int = Field(ge=0)
    coins: int = Field(ge=0)


class ReportContent(BaseModel):
    accuracy: float = Field(ge=0, le=100)
    mastered_points: list[str]
    weak_points: list[str]
    three_line_summary: list[str] = Field(min_length=3, max_length=3)
    advice: list[str] = Field(min_length=1)
    share_quote: str = Field(min_length=1, max_length=300)

    @field_validator(
        "mastered_points", "weak_points", "three_line_summary", "advice"
    )
    @classmethod
    def validate_list_text(cls, value: list[str]) -> list[str]:
        if any(not item.strip() for item in value):
            raise ValueError("列表内容不能为空")
        return value

    @field_validator("share_quote")
    @classmethod
    def validate_share_quote(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("分享文案不能为空")
        return value


class Report(ReportContent):
    score_summary: ScoreSummary
