from uuid import uuid4


class ReportArchiveService:
    def __init__(self):
        self.items: dict[tuple[str, str], dict] = {}

    async def save(self, user_id: str, period: str, report: dict) -> dict:
        item = {"id": str(uuid4()), "period": period, **report}
        self.items[(user_id, item["id"])] = item
        return item

    async def list(self, user_id: str, period: str = "all") -> list[dict]:
        return [item for (owner, _), item in self.items.items() if owner == user_id and (period == "all" or item["period"] == period)]

    async def detail(self, user_id: str, report_id: str) -> dict | None:
        return self.items.get((user_id, report_id))
