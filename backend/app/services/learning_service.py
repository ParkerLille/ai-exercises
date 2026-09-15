from datetime import datetime, timezone
from uuid import uuid4
from app.services.scoring_service import score_answers
from app.models.learning import AttemptSummary, AttemptDetail
from app.services.mistake_service import MistakeService
from app.services.statistics_service import StatisticsService
from app.services.study_service import StudyService
from app.services.report_archive_service import ReportArchiveService

class LearningService:
    def __init__(self):
        self.attempts = {}
        self.users = {}
        self.mistakes = MistakeService()
        self.statistics = StatisticsService()
        self.study = StudyService()
        self.report_archives = ReportArchiveService()

    async def archive(self, user_id, submission_id, quiz, records, report):
        key = (user_id, submission_id)
        if key in self.attempts:
            return self.attempts[key]
        score = score_answers(quiz.questions, records)
        self.users.setdefault(user_id, {"xp": 0, "coins": 0})
        self.users[user_id]["xp"] += score.xp
        self.users[user_id]["coins"] += score.coins
        for question, record in zip(quiz.questions, records):
            await self.mistakes.record_answer(user_id, question.model_dump(), record.selected_answers)
        await self.statistics.record(user_id, datetime.now(timezone.utc), score.total_count, score.correct_count, sum(record.duration_ms for record in records))
        now = datetime.now(timezone.utc).isoformat()
        summary = AttemptSummary(id=str(uuid4()), title=quiz.title, status="passed" if score.accuracy >= 60 else "review", correct_count=score.correct_count, total_count=score.total_count, accuracy=score.accuracy, xp_earned=score.xp, coins_earned=score.coins, completed_at=now)
        detail = AttemptDetail(**summary.model_dump(), quiz=quiz, answer_records=records, report=report.model_copy(update={"accuracy": score.accuracy, "score_summary": score}))
        self.attempts[key] = detail
        await self.report_archives.save(user_id, "topic", {"title": quiz.title, "attempt_id": detail.id, "report": detail.report.model_dump()})
        return detail

    async def list(self, user_id, status="all"):
        items = [item for (owner, _), item in self.attempts.items() if owner == user_id and item.status != "deleted"]
        return [item for item in items if status == "all" or (status == "passed" and item.status == "passed") or (status == "review" and item.status == "review")]

    async def detail(self, user_id, attempt_id):
        return next((item for (owner, _), item in self.attempts.items() if owner == user_id and item.id == attempt_id and item.status != "deleted"), None)

    async def delete(self, user_id, attempt_id):
        item = await self.detail(user_id, attempt_id)
        if item:
            item.status = "deleted"
        return item is not None

    async def retry(self, user_id, attempt_id):
        item = await self.detail(user_id, attempt_id)
        if item is None:
            return None
        quiz = item.quiz.model_copy(deep=True) if hasattr(item.quiz, "model_copy") else dict(item.quiz)
        if isinstance(quiz, dict):
            quiz["quiz_id"] = str(uuid4())
        else:
            quiz.quiz_id = str(uuid4())
        return quiz

    async def user_summary(self, user_id: str) -> dict:
        attempts = [
            item for (owner, _), item in self.attempts.items()
            if owner == user_id and item.status != "deleted"
        ]
        statistics = await self.statistics.summary(user_id)
        balance = self.users.get(user_id, {"xp": 0, "coins": 0})
        days = {item.completed_at[:10] for item in attempts}
        return {
            "total_attempts": len(attempts),
            "total_questions": statistics.total_questions,
            "accuracy": statistics.accuracy,
            "xp": balance["xp"],
            "coins": balance["coins"],
            "streak_days": len(days),
            "focus_minutes": statistics.focus_minutes,
            "badge_count": 0,
        }
