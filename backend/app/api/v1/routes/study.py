from fastapi import APIRouter, Depends
from app.core.auth import get_current_user
from app.models.common import ApiResponse
from app.models.learning import StudyPlanUpdate
from app.api.v1.routes.history import _service
from app.core.errors import AppError

router = APIRouter(prefix="/study", tags=["study"])

@router.get("/statistics", response_model=ApiResponse[dict])
async def statistics(user=Depends(get_current_user)):
    if hasattr(_service, "repository"):
        return ApiResponse(data=await _service.repository.statistics(user["id"]))
    result = await _service.statistics.summary(user["id"])
    return ApiResponse(data=result.__dict__)

@router.get("/tasks/current", response_model=ApiResponse[list[dict]])
async def current_tasks(user=Depends(get_current_user)):
    return ApiResponse(data=[task.__dict__ for (owner, _), task in _service.study.tasks.items() if owner == user["id"] and task.status == "pending"])


@router.get("/plans/current", response_model=ApiResponse[dict])
async def current_plan(user=Depends(get_current_user)):
    return ApiResponse(data=(await _service.study.current_plan(user["id"])).__dict__)


@router.put("/plans/current", response_model=ApiResponse[dict])
async def update_plan(payload: StudyPlanUpdate, user=Depends(get_current_user)):
    if not payload.reminder_enabled and payload.reminder_time is not None:
        raise AppError(4003, "关闭提醒时不能设置提醒时间", 400)
    plan = await _service.study.update_plan(user["id"], payload.target_question_count, payload.reminder_enabled, payload.reminder_time)
    return ApiResponse(data=plan.__dict__)


@router.post("/tasks/{task_id}/complete", response_model=ApiResponse[dict])
async def complete_task(task_id: str, user=Depends(get_current_user)):
    try:
        task = await _service.study.complete_task(user["id"], task_id)
    except KeyError as error:
        raise AppError(4040, "复习任务不存在", 404) from error
    return ApiResponse(data=task.__dict__)
