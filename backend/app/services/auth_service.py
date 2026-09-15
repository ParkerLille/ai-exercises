import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from app.integrations.wechat import WechatClient


def _hash(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


class AuthService:
    def __init__(self, wechat: WechatClient, users, sessions, ttl_seconds: int = 2_592_000):
        self.wechat, self.users, self.sessions, self.ttl_seconds = wechat, users, sessions, ttl_seconds

    async def login(self, code: str, nickname: str | None = None, avatar_url: str | None = None):
        identity = await self.wechat.exchange_code(code)
        user = await self.users.get_or_create(_hash(identity["openid"]), _hash(identity["unionid"]) if identity.get("unionid") else None, nickname, avatar_url)
        token = secrets.token_urlsafe(32)
        expires_at = datetime.now(timezone.utc) + timedelta(seconds=self.ttl_seconds)
        await self.sessions.create(user["id"], _hash(token), expires_at)
        from app.models.user import LoginResult, UserProfile
        return LoginResult(access_token=token, expires_at=expires_at, user=UserProfile.model_validate({"xp": 0, "coins": 0, **user}))

    async def authenticate(self, token: str) -> dict:
        session = await self.sessions.get_active(_hash(token))
        if not session or session.get("revoked_at") or _as_utc(session["expires_at"]) <= datetime.now(timezone.utc):
            raise ValueError("会话已失效")
        return await self.users.get_by_id(session["user_id"])

    async def logout(self, token: str) -> None:
        await self.sessions.revoke(_hash(token))

    async def delete_account(self, user_id: str) -> None:
        await self.sessions.revoke_all(user_id)
        if hasattr(self.users, "delete_account"):
            await self.users.delete_account(user_id)
