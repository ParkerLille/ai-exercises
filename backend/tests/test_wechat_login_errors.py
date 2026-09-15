import pytest

from app.integrations.wechat import HttpWechatClient


class FakeResponse:
    def raise_for_status(self):
        return None

    def json(self):
        return {"errcode": 40029, "errmsg": "invalid code"}


@pytest.mark.asyncio
async def test_wechat_invalid_code_exposes_safe_error_code():
    async def request(_url, _params):
        return FakeResponse()

    client = HttpWechatClient(request)

    with pytest.raises(ValueError, match="微信登录失败（40029）"):
        await client.exchange_code("code")
