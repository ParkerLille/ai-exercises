from __future__ import annotations

from dataclasses import dataclass
import hashlib
from uuid import uuid4

from app.models.quiz import Quiz, Question


@dataclass
class MistakeItem:
    id: str
    question: dict
    wrong_count: int = 0
    correct_count: int = 0
    status: str = "reviewing"
    last_reviewed_at: str | None = None


class MistakeService:
    def __init__(self):
        self.items: dict[tuple[str, str], MistakeItem] = {}

    @staticmethod
    def fingerprint(question: dict) -> str:
        return hashlib.sha256(question["id"].encode()).hexdigest()

    async def record_answer(self, user_id: str, question: dict, selected_answers: list[str]) -> MistakeItem:
        key = (user_id, self.fingerprint(question))
        item = self.items.get(key)
        if set(selected_answers) == set(question["answer"]):
            if item is None:
                item = MistakeItem(id=key[1], question=question)
                self.items[key] = item
            item.correct_count += 1
            item.status = "mastered"
            return item
        if item is None:
            item = MistakeItem(id=key[1], question=question)
            self.items[key] = item
        item.wrong_count += 1
        item.status = "reviewing"
        return item

    async def list(self, user_id: str, status: str = "all") -> list[MistakeItem]:
        return [item for (owner, _), item in self.items.items() if owner == user_id and (status == "all" or item.status == status)]

    async def detail(self, user_id: str, mistake_id: str) -> MistakeItem | None:
        return self.items.get((user_id, mistake_id))

    async def practice(self, user_id: str, mistake_ids: list[str] | None = None, limit: int = 3) -> Quiz:
        if not 3 <= limit <= 20:
            raise ValueError("专项练习题量必须在 3 到 20 之间")
        candidates = await self.list(user_id, "all")
        if mistake_ids:
            selected = [item for item in candidates if item.id in set(mistake_ids)]
        else:
            selected = candidates
        questions = [Question.model_validate(item.question) for item in selected[:limit]]
        if len(questions) < 3:
            raise ValueError("可用于专项练习的错题不足 3 道")
        return Quiz(
            quiz_id=str(uuid4()),
            title="错题专项复习",
            summary="根据你的错题知识点生成的专项练习",
            user_input="错题专项复习",
            questions=questions,
        )
