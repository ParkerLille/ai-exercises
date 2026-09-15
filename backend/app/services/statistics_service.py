from dataclasses import dataclass
from datetime import datetime


@dataclass
class Statistics:
    total_questions: int = 0
    correct_questions: int = 0
    focus_minutes: int = 0
    accuracy: float = 0
    insufficient_data: bool = True


class StatisticsService:
    def __init__(self):
        self.records: dict[str, list[tuple[datetime, int, int, int]]] = {}

    async def record(self, user_id, completed_at, total_questions, correct_questions, duration_ms):
        self.records.setdefault(user_id, []).append((completed_at, total_questions, correct_questions, duration_ms))

    async def summary(self, user_id):
        records = self.records.get(user_id, [])
        total = sum(item[1] for item in records)
        correct = sum(item[2] for item in records)
        focus = sum(min(item[3], 600_000) for item in records) // 60_000
        return Statistics(total_questions=total, correct_questions=correct, focus_minutes=focus, accuracy=round(correct / total * 100, 2) if total else 0, insufficient_data=not bool(records))
