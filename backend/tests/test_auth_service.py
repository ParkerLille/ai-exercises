import hashlib
from datetime import datetime, timedelta, timezone

import pytest

from app.services.auth_service import AuthService


class FakeWechat:
    def __init__(self, result):
        self.result = result

    async def exchange_code(self, code: str):
        return self.result


class FakeUsers:
    def __init__(self):
        self.users = {}

    async def get_or_create(self, openid_hash, unionid_hash=None, nickname=None, avatar_url=None):
        if openid_hash not in self.users:
            self.users[openid_hash] = {"id": "u1", "nickname": nickname or "学习者", "avatar_url": avatar_url}
        return self.users[openid_hash]

    async def get_by_id(self, user_id):
        return next(item for item in self.users.values() if item["id"] == user_id)


class FakeSessions:
    def __init__(self):
        self.items = {}

    async def create(self, user_id, token_hash, expires_at):
        self.items[token_hash] = {"user_id": user_id, "expires_at": expires_at, "revoked_at": None}

    async def get_active(self, token_hash):
        return self.items.get(token_hash)


@pytest.mark.asyncio
async def test_wechat_login_is_idempotent_and_does_not_store_session_key():
    users = FakeUsers()
    sessions = FakeSessions()
    service = AuthService(FakeWechat({"openid": "openid-1", "session_key": "secret"}), users, sessions, ttl_seconds=3600)

    first = await service.login("one", nickname="小明")
    second = await service.login("two", nickname="小明")

    assert first.user.id == second.user.id == "u1"
    assert len(users.users) == 1
    assert all("session_key" not in item for item in users.users.values())
    assert hashlib.sha256(b"openid-1").hexdigest() in users.users


@pytest.mark.asyncio
async def test_expired_or_revoked_token_is_rejected():
    users = FakeUsers()
    sessions = FakeSessions()
    service = AuthService(FakeWechat({"openid": "openid-1"}), users, sessions, ttl_seconds=3600)
    result = await service.login("one")
    sessions.items[hashlib.sha256(result.access_token.encode()).hexdigest()]["expires_at"] = datetime.now(timezone.utc) - timedelta(seconds=1)

    with pytest.raises(ValueError, match="会话已失效"):
        await service.authenticate(result.access_token)


@pytest.mark.asyncio
async def test_authenticate_accepts_mysql_naive_utc_expiry():
    users = FakeUsers()
    sessions = FakeSessions()
    service = AuthService(FakeWechat({"openid": "openid-1"}), users, sessions, ttl_seconds=3600)
    result = await service.login("one")
    sessions.items[hashlib.sha256(result.access_token.encode()).hexdigest()]["expires_at"] = datetime.now().replace(microsecond=0) + timedelta(seconds=60)

    user = await service.authenticate(result.access_token)

    assert user["id"] == "u1"
