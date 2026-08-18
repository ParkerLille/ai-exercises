from typing import Any


class FakeQuizChain:
    def __init__(self, result: Any) -> None:
        self.result = result
        self.values: dict[str, Any] | None = None

    async def ainvoke(self, values: dict[str, Any]) -> Any:
        self.values = values
        return self.result


class FakeReportChain(FakeQuizChain):
    pass
