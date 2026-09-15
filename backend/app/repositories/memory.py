from datetime import datetime


class MemoryUsers:
    def __init__(self):
        self.items = {}

    async def get_or_create(self, openid_hash, unionid_hash=None, nickname=None, avatar_url=None):
        if openid_hash not in self.items:
            self.items[openid_hash] = {"id": f"u{len(self.items) + 1}", "nickname": nickname or "学习者", "avatar_url": avatar_url, "xp": 0, "coins": 0}
        return self.items[openid_hash]

    async def get_by_id(self, user_id):
        return next((item for item in self.items.values() if item["id"] == user_id), None)


class MemorySessions:
    def __init__(self):
        self.items = {}

    async def create(self, user_id, token_hash, expires_at):
        self.items[token_hash] = {"user_id": user_id, "expires_at": expires_at, "revoked_at": None}

    async def get_active(self, token_hash):
        return self.items.get(token_hash)

    async def revoke(self, token_hash):
        if token_hash in self.items:
            self.items[token_hash]["revoked_at"] = datetime.now().astimezone()

    async def revoke_all(self, user_id):
        for item in self.items.values():
            if item["user_id"] == user_id:
                item["revoked_at"] = datetime.now().astimezone()


memory_users = MemoryUsers()
memory_sessions = MemorySessions()
