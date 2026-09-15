from fastapi import APIRouter, Depends

from app.core.auth import get_auth_service, get_current_user
from app.core.errors import AppError
from app.models.common import ApiResponse
from app.models.user import ProfileUpdate, UserProfile
from app.api.v1.routes.history import _service

router = APIRouter(prefix="/user", tags=["user"])


@router.patch("/profile", response_model=ApiResponse[UserProfile])
async def update_profile(payload: ProfileUpdate, user=Depends(get_current_user), service=Depends(get_auth_service)):
    if payload.nickname is None and payload.avatar_url is None:
        raise AppError(4221, "至少提供一项资料", 422)
    repository = service.users
    if not hasattr(repository, "update_profile"):
        raise AppError(5001, "用户资料服务未配置", 500)
    updated = await repository.update_profile(user["id"], payload.nickname, payload.avatar_url)
    return ApiResponse(data=UserProfile.model_validate(updated))


@router.get("/summary", response_model=ApiResponse[dict])
async def summary(user=Depends(get_current_user)):
    return ApiResponse(data=await _service.user_summary(user["id"]))
