import pytest
from datetime import datetime, timezone

from app.services.statistics_service import StatisticsService


@pytest.mark.asyncio
async def test_statistics_caps_focus_time_and_returns_real_totals():
    service = StatisticsService()
    await service.record("u1", datetime(2026, 8, 23, tzinfo=timezone.utc), 3, 2, 700_000)

    result = await service.summary("u1")

    assert result.total_questions == 3
    assert result.correct_questions == 2
    assert result.focus_minutes == 10
    assert result.accuracy == 66.67


@pytest.mark.asyncio
async def test_empty_statistics_are_marked_insufficient():
    result = await StatisticsService().summary("new")
    assert result.insufficient_data is True
    assert result.total_questions == 0
