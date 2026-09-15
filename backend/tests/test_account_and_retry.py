import pytest

from app.services.auth_service import AuthService
from app.services.learning_service import LearningService


class Sessions:
    def __init__(self): self.revoked = []
    async def revoke_all(self, user_id): self.revoked.append(user_id)


@pytest.mark.asyncio
async def test_delete_account_revokes_all_sessions():
    sessions = Sessions()
    service = AuthService(None, None, sessions)
    await service.delete_account("u1")
    assert sessions.revoked == ["u1"]


@pytest.mark.asyncio
async def test_retry_returns_a_new_quiz_without_mutating_history():
    service = LearningService()
    original = type("Attempt", (), {"id": "a1", "status": "passed", "quiz": {"quiz_id": "q1", "title": "原题"}})()
    service.attempts[("u1", "s1")] = original

    retry = await service.retry("u1", "a1")

    assert retry["quiz_id"] != "q1"
    assert original.quiz["quiz_id"] == "q1"
