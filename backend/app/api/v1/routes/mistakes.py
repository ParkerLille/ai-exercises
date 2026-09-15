from fastapi import APIRouter, Depends
from app.core.auth import get_current_user
from app.models.common import ApiResponse
from app.models.learning import MistakePracticeRequest, MistakeStatusUpdate
from app.api.v1.routes.history import _service
from app.core.errors import AppError

router = APIRouter(prefix="/learning/mistakes", tags=["mistakes"])

@router.get("", response_model=ApiResponse[list[dict]])
async def mistakes(status: str = "all", user=Depends(get_current_user)):
    if hasattr(_service, "repository"):
        return ApiResponse(data=await _service.repository.mistakes(user["id"], status))
    return ApiResponse(data=[item.__dict__ for item in await _service.mistakes.list(user["id"], status)])


@router.get("/{mistake_id}", response_model=ApiResponse[dict])
async def detail_mistake(mistake_id: str, user=Depends(get_current_user)):
    if hasattr(_service, "repository"):
        item = await _service.repository.mistake_detail(user["id"], mistake_id)
    else:
        item = await _service.mistakes.detail(user["id"], mistake_id)
        item = item.__dict__ if item else None
    if item is None:
        raise AppError(4040, "错题不存在", 404)
    return ApiResponse(data=item)


@router.post("/practice", response_model=ApiResponse[object])
async def practice_mistakes(payload: MistakePracticeRequest, user=Depends(get_current_user)):
    try:
        quiz = await _service.mistakes.practice(user["id"], payload.mistake_ids, payload.limit)
    except ValueError as error:
        raise AppError(4003, str(error), 400) from error
    return ApiResponse(data=quiz)


@router.patch("/{mistake_id}", response_model=ApiResponse[dict])
async def update_mistake(mistake_id: str, payload: MistakeStatusUpdate, user=Depends(get_current_user)):
    status = payload.status
    if hasattr(_service, "repository"):
        item = await _service.repository.update_mistake(user["id"], mistake_id, status)
        if item is None:
            raise AppError(4040, "错题不存在或状态无效", 404)
        return ApiResponse(data=item)
    item = next((item for (owner, fingerprint), item in _service.mistakes.items.items() if owner == user["id"] and fingerprint == mistake_id), None)
    if item is None:
        raise AppError(4040, "错题不存在", 404)
    if status not in {"reviewing", "mastered", "snoozed"}:
        raise AppError(4220, "错题状态无效", 422)
    item.status = status
    return ApiResponse(data=item.__dict__)
