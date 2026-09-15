import json
from datetime import datetime
from uuid import uuid4

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine


class MySQLUserRepository:
    def __init__(self, database_url: str):
        if not database_url:
            raise ValueError("DATABASE_URL 未配置")
        async_url = database_url.replace("mysql+pymysql://", "mysql+aiomysql://", 1)
        self.engine = create_async_engine(async_url, pool_pre_ping=True)
        self.sessions = async_sessionmaker(self.engine, expire_on_commit=False)

    async def get_or_create(self, openid_hash, unionid_hash=None, nickname=None, avatar_url=None):
        async with self.sessions() as session:
            result = await session.execute(text("SELECT id, nickname, avatar_url, xp, coins FROM users WHERE wechat_openid_hash=:openid AND deleted_at IS NULL"), {"openid": openid_hash})
            user = result.mappings().first()
            if not user:
                user_id = str(uuid4())
                await session.execute(text("INSERT INTO users (id, wechat_openid_hash, unionid_hash, nickname, avatar_url) VALUES (:id,:openid,:unionid,:nickname,:avatar)"), {"id": user_id, "openid": openid_hash, "unionid": unionid_hash, "nickname": nickname or "学习者", "avatar": avatar_url})
                user = {"id": user_id, "nickname": nickname or "学习者", "avatar_url": avatar_url, "xp": 0, "coins": 0}
            else:
                user = dict(user)
            await session.commit()
            return user

    async def get_by_id(self, user_id):
        async with self.sessions() as session:
            result = await session.execute(text("SELECT id, nickname, avatar_url, xp, coins FROM users WHERE id=:id AND deleted_at IS NULL"), {"id": user_id})
            return result.mappings().first()

    async def update_profile(self, user_id, nickname=None, avatar_url=None):
        fields = []
        params = {"id": user_id}
        if nickname is not None:
            fields.append("nickname=:nickname")
            params["nickname"] = nickname
        if avatar_url is not None:
            fields.append("avatar_url=:avatar")
            params["avatar"] = avatar_url
        if fields:
            async with self.sessions() as session:
                await session.execute(text(f"UPDATE users SET {', '.join(fields)} WHERE id=:id AND deleted_at IS NULL"), params)
                await session.commit()
        return await self.get_by_id(user_id)

    async def delete_account(self, user_id):
        async with self.sessions() as session:
            await session.execute(text("UPDATE users SET deleted_at=UTC_TIMESTAMP(3), nickname='已注销用户', avatar_url=NULL WHERE id=:id"), {"id": user_id})
            await session.commit()


class MySQLSessionRepository:
    def __init__(self, database_url: str):
        if not database_url:
            raise ValueError("DATABASE_URL 未配置")
        async_url = database_url.replace("mysql+pymysql://", "mysql+aiomysql://", 1)
        self.engine = create_async_engine(async_url, pool_pre_ping=True)
        self.sessions = async_sessionmaker(self.engine, expire_on_commit=False)

    async def create(self, user_id, token_hash, expires_at):
        async with self.sessions() as session:
            await session.execute(text("INSERT INTO sessions (id,user_id,token_hash,expires_at) VALUES (:id,:user,:token,:expires)"), {"id": str(uuid4()), "user": user_id, "token": token_hash, "expires": expires_at})
            await session.commit()

    async def get_active(self, token_hash):
        async with self.sessions() as session:
            result = await session.execute(text("SELECT user_id, expires_at, revoked_at FROM sessions WHERE token_hash=:token"), {"token": token_hash})
            return result.mappings().first()

    async def revoke(self, token_hash):
        async with self.sessions() as session:
            await session.execute(text("UPDATE sessions SET revoked_at=UTC_TIMESTAMP(3) WHERE token_hash=:token"), {"token": token_hash})
            await session.commit()

    async def revoke_all(self, user_id):
        async with self.sessions() as session:
            await session.execute(text("UPDATE sessions SET revoked_at=UTC_TIMESTAMP(3) WHERE user_id=:user AND revoked_at IS NULL"), {"user": user_id})
            await session.commit()
