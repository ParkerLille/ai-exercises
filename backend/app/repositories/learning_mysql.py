from __future__ import annotations

import json
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.models.learning import AttemptDetail, AttemptSummary
from app.models.quiz import AnswerRecord, Quiz
from app.models.report import Report
from app.services.scoring_service import score_answers


class MySQLLearningRepository:
    def __init__(self, database_url: str):
        async_url = database_url.replace("mysql+pymysql://", "mysql+aiomysql://", 1)
        self.sessions = async_sessionmaker(create_async_engine(async_url, pool_pre_ping=True), expire_on_commit=False)

    async def archive(self, user_id: str, submission_id: str, quiz: Quiz, records: list[AnswerRecord], report: Report) -> AttemptDetail:
        score = score_answers(quiz.questions, records)
        async with self.sessions.begin() as session:
            existing = await session.execute(text("SELECT id FROM quiz_attempts WHERE user_id=:u AND client_submission_id=:s"), {"u": user_id, "s": submission_id})
            row = existing.first()
            if row:
                return await self.detail(user_id, row.id)
            attempt_id, now = str(uuid4()), datetime.now(timezone.utc)
            status = "passed" if score.accuracy >= 60 else "review"
            await session.execute(text("INSERT INTO quiz_attempts (id,user_id,client_submission_id,source_quiz_id,title,topic,source_type,question_snapshot,status,correct_count,total_count,accuracy,xp_earned,coins_earned,duration_ms,completed_at) VALUES (:id,:u,:s,:qid,:title,:topic,:source,:questions,:status,:correct,:total,:accuracy,:xp,:coins,:duration,:completed)"), {"id": attempt_id, "u": user_id, "s": submission_id, "qid": quiz.quiz_id, "title": quiz.title, "topic": quiz.user_input, "source": quiz.source_type, "questions": json.dumps(quiz.model_dump(), ensure_ascii=False), "status": status, "correct": score.correct_count, "total": score.total_count, "accuracy": score.accuracy, "xp": score.xp, "coins": score.coins, "duration": sum(r.duration_ms for r in records), "completed": now})
            for question in quiz.questions:
                record = next(r for r in records if r.question_id == question.id)
                await session.execute(text("INSERT INTO answer_attempts (id,attempt_id,user_id,question_id,question_snapshot,selected_answers,correct_answers,is_correct,duration_ms,answered_at) VALUES (:id,:attempt,:u,:qid,:question,:selected,:correct,:ok,:duration,:answered)"), {"id": str(uuid4()), "attempt": attempt_id, "u": user_id, "qid": question.id, "question": json.dumps(question.model_dump(), ensure_ascii=False), "selected": json.dumps(record.selected_answers), "correct": json.dumps(question.answer), "ok": set(record.selected_answers) == set(question.answer), "duration": record.duration_ms, "answered": now})
            stored_report = report.model_copy(update={"accuracy": score.accuracy, "score_summary": score})
            await session.execute(text("INSERT INTO report_archives (id,attempt_id,user_id,report_snapshot) VALUES (:id,:attempt,:u,:report)"), {"id": str(uuid4()), "attempt": attempt_id, "u": user_id, "report": json.dumps(stored_report.model_dump(), ensure_ascii=False)})
            await session.execute(text("UPDATE users SET xp=xp+:xp, coins=coins+:coins WHERE id=:u"), {"xp": score.xp, "coins": score.coins, "u": user_id})
        return await self.detail(user_id, attempt_id)

    async def list(self, user_id: str, status: str = "all") -> list[AttemptSummary]:
        clause = "AND status=:status" if status in {"passed", "review"} else ""
        async with self.sessions() as session:
            rows = (await session.execute(text(f"SELECT id,title,status,correct_count,total_count,accuracy,xp_earned,coins_earned,completed_at FROM quiz_attempts WHERE user_id=:u AND status!='deleted' {clause} ORDER BY completed_at DESC"), {"u": user_id, "status": status})).mappings().all()
        return [AttemptSummary(**dict(row), completed_at=row["completed_at"].isoformat()) for row in rows]

    async def detail(self, user_id: str, attempt_id: str) -> AttemptDetail | None:
        async with self.sessions() as session:
            row = (await session.execute(text("SELECT a.*,r.report_snapshot FROM quiz_attempts a JOIN report_archives r ON r.attempt_id=a.id WHERE a.id=:id AND a.user_id=:u AND a.status!='deleted'"), {"id": attempt_id, "u": user_id})).mappings().first()
            if not row:
                return None
            answers = (await session.execute(text("SELECT question_id,selected_answers,is_correct,duration_ms FROM answer_attempts WHERE attempt_id=:id ORDER BY answered_at"), {"id": attempt_id})).mappings().all()
        quiz = Quiz.model_validate(row["question_snapshot"] if isinstance(row["question_snapshot"], dict) else json.loads(row["question_snapshot"]))
        records = [AnswerRecord(question_id=a["question_id"], selected_answers=a["selected_answers"] if isinstance(a["selected_answers"], list) else json.loads(a["selected_answers"]), is_correct=bool(a["is_correct"]), duration_ms=a["duration_ms"]) for a in answers]
        report = Report.model_validate(row["report_snapshot"] if isinstance(row["report_snapshot"], dict) else json.loads(row["report_snapshot"]))
        return AttemptDetail(id=row["id"], title=row["title"], status=row["status"], correct_count=row["correct_count"], total_count=row["total_count"], accuracy=float(row["accuracy"]), xp_earned=row["xp_earned"], coins_earned=row["coins_earned"], completed_at=row["completed_at"].isoformat(), quiz=quiz, answer_records=records, report=report)

    async def delete(self, user_id: str, attempt_id: str) -> bool:
        async with self.sessions.begin() as session:
            result = await session.execute(text("UPDATE quiz_attempts SET status='deleted' WHERE id=:id AND user_id=:u AND status!='deleted'"), {"id": attempt_id, "u": user_id})
        return result.rowcount > 0

    async def mistakes(self, user_id: str, status: str = "all") -> list[dict]:
        clause = "AND status=:status" if status in {"reviewing", "mastered", "snoozed"} else ""
        async with self.sessions() as session:
            rows = (await session.execute(text(f"SELECT id,question_fingerprint,latest_question_snapshot,wrong_count,correct_count,status FROM mistake_items WHERE user_id=:u {clause} ORDER BY last_wrong_at DESC"), {"u": user_id, "status": status})).mappings().all()
        return [{"id": r["id"], "question": r["latest_question_snapshot"] if isinstance(r["latest_question_snapshot"], dict) else json.loads(r["latest_question_snapshot"]), "wrong_count": r["wrong_count"], "correct_count": r["correct_count"], "status": r["status"]} for r in rows]

    async def statistics(self, user_id: str) -> dict:
        async with self.sessions() as session:
            row = (await session.execute(text("SELECT COUNT(*) AS attempts, COALESCE(SUM(total_count),0) AS total, COALESCE(SUM(correct_count),0) AS correct, COALESCE(SUM(LEAST(duration_ms,600000)),0) AS duration FROM quiz_attempts WHERE user_id=:u AND status!='deleted'"), {"u": user_id})).mappings().one()
        total, correct = int(row["total"]), int(row["correct"])
        return {"total_questions": total, "correct_questions": correct, "focus_minutes": int(row["duration"]) // 60000, "accuracy": round(correct / total * 100, 2) if total else 0, "insufficient_data": total == 0}

    async def update_mistake(self, user_id: str, mistake_id: str, status: str) -> dict | None:
        if status not in {"reviewing", "mastered", "snoozed"}:
            return None
        async with self.sessions.begin() as session:
            await session.execute(text("UPDATE mistake_items SET status=:status, last_reviewed_at=UTC_TIMESTAMP(3) WHERE id=:id AND user_id=:u"), {"status": status, "id": mistake_id, "u": user_id})
        items = await self.mistakes(user_id)
        return next((item for item in items if item["id"] == mistake_id), None)
