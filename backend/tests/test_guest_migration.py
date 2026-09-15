import pytest

from app.services.migration_service import GuestMigrationService


@pytest.mark.asyncio
async def test_guest_migration_key_can_only_be_consumed_once():
    service = GuestMigrationService()
    service.issue("key-1", {"quiz_id": "q1"})

    first = await service.consume("key-1", "u1")
    second = await service.consume("key-1", "u1")

    assert first == {"quiz_id": "q1"}
    assert second is None
