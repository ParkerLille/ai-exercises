from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.core.auth import get_current_user
from app.models.common import ApiResponse
from app.services.migration_service import GuestMigrationService

router = APIRouter(prefix="/learning", tags=["learning"])
service = GuestMigrationService()


class MigrationRequest(BaseModel):
    guest_migration_key: str = Field(min_length=1, max_length=256)


@router.post("/guest-migration", response_model=ApiResponse[dict])
async def migrate(payload: MigrationRequest, user=Depends(get_current_user)):
    result = await service.consume(payload.guest_migration_key, user["id"])
    return ApiResponse(data={"migrated": result is not None})
