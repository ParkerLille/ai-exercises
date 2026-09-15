from typing import Protocol

import httpx

from app.core.config import get_settings


class WechatClient(Protocol):
    async def exchange_code(self, code: str) -> dict[str, str]: ...


class HttpWechatClient:
    def __init__(self, request=None):
        self._request = request

    async def exchange_code(self, code: str) -> dict[str, str]:
        settings = get_settings()
        params = {
                "appid": settings.wechat_app_id,
                "secret": settings.wechat_app_secret,
                "js_code": code,
                "grant_type": "authorization_code",
            }
        if self._request is not None:
            response = await self._request(settings.wechat_code2session_url, params)
        else:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(settings.wechat_code2session_url, params=params)
        response.raise_for_status()
        data = response.json()
        if "errcode" in data or not data.get("openid"):
            error_code = data.get("errcode", "unknown")
            raise ValueError(f"微信登录失败（{error_code}）")
        return {key: value for key, value in data.items() if key in {"openid", "unionid"}}
