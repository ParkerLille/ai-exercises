class GuestMigrationService:
    def __init__(self):
        self.pending: dict[str, dict] = {}

    def issue(self, key: str, payload: dict) -> None:
        self.pending[key] = payload

    async def consume(self, key: str, user_id: str) -> dict | None:
        return self.pending.pop(key, None)
