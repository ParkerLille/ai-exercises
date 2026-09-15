from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.errors import AppError
from app.integrations.wechat import HttpWechatClient
from app.services.auth_service import AuthService

security = HTTPBearer(auto_error=False)


def get_auth_service() -> AuthService:
    from app.core.config import get_settings
    from app.repositories.mysql import MySQLSessionRepository, MySQLUserRepository
    settings = get_settings()
    return AuthService(HttpWechatClient(), MySQLUserRepository(settings.database_url), MySQLSessionRepository(settings.database_url), settings.auth_token_ttl_seconds)


async def get_current_user(credentials: HTTPAuthorizationCredentials | None = Depends(security), service: AuthService = Depends(get_auth_service)) -> dict:
    if not credentials or credentials.scheme.lower() != "bearer":
        raise AppError(4001, "请先登录", 401)
    try:
        return await service.authenticate(credentials.credentials)
    except ValueError as error:
        raise AppError(4001, str(error), 401) from error
