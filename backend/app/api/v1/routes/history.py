from fastapi import APIRouter, Depends
from app.core.auth import get_current_user
from app.models.common import ApiResponse
from app.models.learning import ArchiveRequest, AttemptDetail, AttemptSummary
from app.services.learning_service import LearningService
from app.core.config import get_settings
from app.repositories.learning_mysql import MySQLLearningRepository
from app.core.errors import AppError

router = APIRouter(prefix="/learning/attempts", tags=["learning"])
_service = LearningService()
if get_settings().database_url and get_settings().learning_storage == "mysql":
    _service.repository = MySQLLearningRepository(get_settings().database_url)

@router.post("/archive", response_model=ApiResponse[AttemptDetail])
async def archive(payload: ArchiveRequest, user=Depends(get_current_user)):
    if hasattr(_service, "repository"):
        return ApiResponse(data=await _service.repository.archive(user["id"], payload.client_submission_id, payload.quiz, payload.answer_records, payload.report))
    return ApiResponse(data=await _service.archive(user["id"], payload.client_submission_id, payload.quiz, payload.answer_records, payload.report))

@router.get("", response_model=ApiResponse[list[AttemptSummary]])
async def history(status: str = "all", user=Depends(get_current_user)):
    if hasattr(_service, "repository"):
        return ApiResponse(data=await _service.repository.list(user["id"], status))
    return ApiResponse(data=await _service.list(user["id"], status))

@router.get("/{attempt_id}", response_model=ApiResponse[AttemptDetail])
async def detail(attempt_id: str, user=Depends(get_current_user)):
    if hasattr(_service, "repository"):
        item = await _service.repository.detail(user["id"], attempt_id)
        if item is None:
            raise AppError(4040, "记录不存在", 404)
        return ApiResponse(data=item)
    item = await _service.detail(user["id"], attempt_id)
    if item is None:
        from app.core.errors import AppError
        raise AppError(4040, "记录不存在", 404)
    return ApiResponse(data=item)

@router.delete("/{attempt_id}", response_model=ApiResponse[dict])
async def remove(attempt_id: str, user=Depends(get_current_user)):
    if hasattr(_service, "repository"):
        return ApiResponse(data={"deleted": await _service.repository.delete(user["id"], attempt_id)})
    return ApiResponse(data={"deleted": await _service.delete(user["id"], attempt_id)})

@router.post("/{attempt_id}/retry", response_model=ApiResponse[object])
async def retry(attempt_id: str, user=Depends(get_current_user)):
    if hasattr(_service, "repository"):
        item = await _service.repository.detail(user["id"], attempt_id)
        if item is None:
            raise AppError(4040, "记录不存在", 404)
        quiz = item.quiz.model_copy(deep=True)
        from uuid import uuid4
        quiz.quiz_id = str(uuid4())
        return ApiResponse(data=quiz)
    item = await _service.retry(user["id"], attempt_id)
    if item is None:
        from app.core.errors import AppError
        raise AppError(4040, "记录不存在", 404)
    return ApiResponse(data=item)
