from collections.abc import Iterable
from typing import Any
from uuid import uuid4

from pydantic import ValidationError

from app.core.errors import AppError
from app.llm.output_schemas import QuizOutput
from app.models.quiz import Quiz, validate_quiz_rules
from app.utils.content_filter import ContentPolicyError
from app.utils.text_cleaner import clean_user_input


class QuizService:
    def __init__(self, chain: Any | None, sensitive_words: Iterable[str]) -> None:
        self.chain = chain
        self.sensitive_words = sensitive_words

    async def generate(
        self, user_input: str, question_count: int, difficulty: str
    ) -> Quiz:
        try:
            cleaned_input = clean_user_input(user_input, self.sensitive_words)
        except ContentPolicyError as error:
            raise AppError(4001, "输入内容不符合内容策略", 400) from error
        except ValueError as error:
            raise AppError(4000, str(error), 400) from error

        try:
            if self.chain is None:
                from app.llm.quiz_chain import build_quiz_chain

                self.chain = build_quiz_chain()
            raw_output = await self.chain.ainvoke(
                {
                    "user_input": cleaned_input,
                    "question_count": question_count,
                    "difficulty": difficulty,
                }
            )
        except AppError:
            raise
        except Exception as error:
            raise AppError(5002, "题目生成服务暂时不可用", 502) from error

        try:
            output = (
                raw_output
                if isinstance(raw_output, QuizOutput)
                else QuizOutput.model_validate(raw_output)
            )
            quiz = Quiz(
                quiz_id=f"quiz-{uuid4().hex}",
                title=output.title,
                summary=output.summary,
                source_type="text",
                user_input=cleaned_input,
                questions=output.questions,
            )
        except (ValidationError, TypeError, ValueError) as error:
            raise AppError(4002, "模型返回的数据结构无效", 502) from error

        try:
            validate_quiz_rules(quiz, question_count)
            expected_types = {
                "single": question_count - 2,
                "multiple": 1,
                "judge": 1,
            }
            actual_types = {
                kind: sum(question.type == kind for question in quiz.questions)
                for kind in expected_types
            }
            if actual_types != expected_types:
                raise ValueError("题型配比不符合要求")
        except ValueError as error:
            raise AppError(4003, "生成题目不符合业务规则", 502) from error
        return quiz
