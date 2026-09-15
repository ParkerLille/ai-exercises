from typing import Literal
from pydantic import BaseModel, Field
from app.models.quiz import AnswerRecord, Quiz
from app.models.report import Report

class ArchiveRequest(BaseModel):
    client_submission_id: str = Field(min_length=1, max_length=100)
    quiz: Quiz
    answer_records: list[AnswerRecord]
    report: Report

class AttemptSummary(BaseModel):
    id: str
    title: str
    status: Literal['passed', 'review', 'report_failed', 'deleted']
    correct_count: int
    total_count: int
    accuracy: float
    xp_earned: int
    coins_earned: int
    completed_at: str

class AttemptDetail(AttemptSummary):
    quiz: Quiz
    answer_records: list[AnswerRecord]
    report: Report


class MistakeStatusUpdate(BaseModel):
    status: Literal["reviewing", "mastered", "snoozed"]


class MistakePracticeRequest(BaseModel):
    mistake_ids: list[str] | None = None
    limit: int = Field(default=3, ge=3, le=20)


class StudyPlanUpdate(BaseModel):
    target_question_count: int = Field(ge=1, le=200)
    reminder_enabled: bool = False
    reminder_time: str | None = Field(default=None, pattern=r"^\d{2}:\d{2}$")
