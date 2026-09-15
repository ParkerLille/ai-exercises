import pytest

from app.services.report_archive_service import ReportArchiveService


@pytest.mark.asyncio
async def test_report_archive_is_scoped_to_user_and_period():
    service = ReportArchiveService()
    await service.save("u1", "weekly", {"title": "本周报告"})
    await service.save("u2", "weekly", {"title": "他人报告"})

    reports = await service.list("u1", "weekly")

    assert len(reports) == 1
    assert reports[0]["title"] == "本周报告"


@pytest.mark.asyncio
async def test_report_archive_detail_returns_none_for_other_user():
    service = ReportArchiveService()
    report = await service.save("u1", "topic", {"title": "专题报告"})

    assert await service.detail("u2", report["id"]) is None
