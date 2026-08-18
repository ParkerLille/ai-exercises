from fastapi import APIRouter, Depends

from app.models.common import ApiResponse
from app.models.report import Report, ReportRequest
from app.services.report_service import ReportService


router = APIRouter(prefix="/report", tags=["report"])


def get_report_service() -> ReportService:
    return ReportService(chain=None)


@router.post("/generate", response_model=ApiResponse[Report])
async def generate_report(
    request: ReportRequest,
    service: ReportService = Depends(get_report_service),
) -> ApiResponse[Report]:
    report = await service.generate(request)
    return ApiResponse(data=report)
