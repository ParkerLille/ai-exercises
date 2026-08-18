from pydantic import BaseModel, Field

from app.models.quiz import Question


class QuizOutput(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    summary: str = Field(min_length=1, max_length=500)
    questions: list[Question] = Field(min_length=3, max_length=5)
