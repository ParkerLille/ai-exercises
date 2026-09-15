from fastapi import APIRouter, Depends
from app.core.auth import get_current_user
from app.core.errors import AppError
from app.models.common import ApiResponse
from app.api.v1.routes.history import _service
from app.core.errors import AppError

router = APIRouter(prefix="/study/reports", tags=["study"])

@router.get("", response_model=ApiResponse[list[dict]])
async def reports(period: str = "all", user=Depends(get_current_user)):
    if hasattr(_service, "repository"):
        return ApiResponse(data=await _service.repository.list(user["id"], "all"))
    return ApiResponse(data=await _service.report_archives.list(user["id"], period))

@router.get("/{report_id}", response_model=ApiResponse[dict])
async def report_detail(report_id: str, user=Depends(get_current_user)):
    if hasattr(_service, "repository"):
        item = await _service.repository.detail(user["id"], report_id)
        if item is None:
            raise AppError(4040, "报告不存在", 404)
        return ApiResponse(data=item.report.model_dump())
    item = await _service.report_archives.detail(user["id"], report_id)
    if item is None:
        raise AppError(4040, "报告不存在", 404)
    return ApiResponse(data=item)
