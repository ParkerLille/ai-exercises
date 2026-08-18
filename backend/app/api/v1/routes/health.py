from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

from app.models.common import ApiResponse


router = APIRouter(tags=["health"])


class HealthData(BaseModel):
    status: Literal["ok"] = "ok"


@router.get("/health", response_model=ApiResponse[HealthData])
def health() -> ApiResponse[HealthData]:
    return ApiResponse(data=HealthData())

