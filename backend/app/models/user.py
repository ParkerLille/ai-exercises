from datetime import datetime
from pydantic import BaseModel, Field


class UserProfile(BaseModel):
    id: str
    nickname: str = Field(min_length=1, max_length=64)
    avatar_url: str | None = None
    xp: int = Field(ge=0)
    coins: int = Field(ge=0)


class WechatLoginRequest(BaseModel):
    code: str = Field(min_length=1, max_length=256)
    nickname: str | None = Field(default=None, max_length=64)
    avatar_url: str | None = Field(default=None, max_length=512)
    guest_migration_key: str | None = Field(default=None, max_length=256)


class LoginResult(BaseModel):
    access_token: str
    expires_at: datetime
    user: UserProfile


class ProfileUpdate(BaseModel):
    nickname: str | None = Field(default=None, max_length=64)
    avatar_url: str | None = Field(default=None, max_length=512)
