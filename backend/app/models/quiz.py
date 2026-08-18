from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator


Difficulty = Literal["easy", "medium", "hard"]
QuestionType = Literal["single", "multiple", "judge"]


class QuizRequest(BaseModel):
    user_input: str = Field(min_length=1, max_length=2000)
    question_count: int = Field(default=5, ge=3, le=5)
    difficulty: Literal["mixed", "easy", "medium", "hard"] = "mixed"

    @field_validator("user_input")
    @classmethod
    def validate_user_input(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("用户输入不能为空")
        return value


class Option(BaseModel):
    key: str = Field(min_length=1, max_length=1, pattern=r"^[A-Z]$")
    text: str = Field(min_length=1, max_length=200)

    @field_validator("text")
    @classmethod
    def validate_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("选项内容不能为空")
        return value


class Question(BaseModel):
    id: str = Field(min_length=1, max_length=64)
    type: QuestionType
    stem: str = Field(min_length=1, max_length=500)
    options: list[Option] = Field(min_length=2, max_length=6)
    answer: list[str] = Field(min_length=1, max_length=6)
    explanation: str = Field(min_length=1, max_length=1000)
    knowledge_point: str = Field(min_length=1, max_length=100)
    difficulty: Difficulty

    @field_validator("id", "stem", "explanation", "knowledge_point")
    @classmethod
    def validate_non_whitespace_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("字段不能为空")
        return value

    @field_validator("answer")
    @classmethod
    def validate_answer_keys(cls, value: list[str]) -> list[str]:
        if any(len(key) != 1 or not key.isascii() or not key.isupper() for key in value):
            raise ValueError("答案键必须为单个大写英文字母")
        if len(set(value)) != len(value):
            raise ValueError("答案键不能重复")
        return value

    @model_validator(mode="after")
    def validate_question_rules(self) -> "Question":
        option_keys = [option.key for option in self.options]
        if len(set(option_keys)) != len(option_keys):
            raise ValueError("选项键不能重复")
        if not set(self.answer).issubset(option_keys):
            raise ValueError("答案键必须存在于选项中")

        if self.type == "single" and len(self.answer) != 1:
            raise ValueError("单选题必须且只能有一个答案")
        if self.type == "multiple" and len(self.answer) < 2:
            raise ValueError("多选题必须至少有两个答案")
        if self.type == "judge":
            expected_options = [("A", "正确"), ("B", "错误")]
            actual_options = [(option.key, option.text) for option in self.options]
            if actual_options != expected_options:
                raise ValueError("判断题选项必须为 A-正确、B-错误")
            if len(self.answer) != 1:
                raise ValueError("判断题必须且只能有一个答案")
        return self


class Quiz(BaseModel):
    quiz_id: str = Field(min_length=1, max_length=64)
    title: str = Field(min_length=1, max_length=100)
    summary: str = Field(min_length=1, max_length=500)
    source_type: Literal["text"] = "text"
    user_input: str = Field(min_length=1, max_length=2000)
    questions: list[Question] = Field(min_length=3, max_length=5)

    @field_validator("quiz_id", "title", "summary", "user_input")
    @classmethod
    def validate_non_whitespace_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("字段不能为空")
        return value


class AnswerRecord(BaseModel):
    question_id: str = Field(min_length=1, max_length=64)
    selected_answers: list[str] = Field(min_length=1, max_length=6)
    is_correct: bool
    duration_ms: int = Field(ge=0)

    @field_validator("question_id")
    @classmethod
    def validate_question_id(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("题目编号不能为空")
        return value

    @field_validator("selected_answers")
    @classmethod
    def validate_selected_answers(cls, value: list[str]) -> list[str]:
        if any(len(key) != 1 or not key.isascii() or not key.isupper() for key in value):
            raise ValueError("所选答案键必须为单个大写英文字母")
        if len(set(value)) != len(value):
            raise ValueError("所选答案键不能重复")
        return value


def validate_quiz_rules(quiz: Quiz, expected_count: int) -> None:
    if not 3 <= expected_count <= 5:
        raise ValueError("预期题量必须在 3 到 5 之间")
    if len(quiz.questions) != expected_count:
        raise ValueError(f"题量应为 {expected_count}，实际为 {len(quiz.questions)}")

    question_ids = [question.id for question in quiz.questions]
    if len(set(question_ids)) != len(question_ids):
        raise ValueError("题目编号不能重复")

    present_types = {question.type for question in quiz.questions}
    required_types = {"single", "multiple", "judge"}
    if present_types != required_types:
        raise ValueError("题型必须覆盖 single、multiple 和 judge")
