from fastapi import APIRouter, Depends, Request

from app.core.auth import get_auth_service, get_current_user
from app.core.errors import AppError
from app.models.common import ApiResponse
from app.models.user import LoginResult, UserProfile, WechatLoginRequest

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/wechat/login", response_model=ApiResponse[LoginResult])
async def wechat_login(payload: WechatLoginRequest, service=Depends(get_auth_service)):
    try:
        result = await service.login(payload.code, payload.nickname, payload.avatar_url)
    except ValueError as error:
        raise AppError(4002, str(error), 401) from error
    return ApiResponse(data=result)


@router.get("/me", response_model=ApiResponse[UserProfile])
async def me(user: dict = Depends(get_current_user)):
    return ApiResponse(data=UserProfile.model_validate(user))


@router.post("/logout", response_model=ApiResponse[None])
async def logout(request: Request, service=Depends(get_auth_service), _user=Depends(get_current_user)):
    authorization = request.headers.get("authorization", "")
    await service.logout(authorization.split(" ", 1)[1])
    return ApiResponse(data=None)


@router.delete("/account", response_model=ApiResponse[dict])
async def delete_account(service=Depends(get_auth_service), user=Depends(get_current_user)):
    await service.delete_account(user["id"])
    return ApiResponse(data={"deleted": True})
