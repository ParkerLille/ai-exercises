from collections.abc import Iterable


class ContentPolicyError(ValueError):
    """Raised when input violates the configured content policy."""

    def __init__(self, matched_word: str) -> None:
        self.matched_word = matched_word
        super().__init__("输入内容不符合内容策略")


def parse_sensitive_words(value: str) -> set[str]:
    return {word.strip() for word in value.split(",") if word.strip()}


def enforce_content_policy(text: str, sensitive_words: Iterable[str]) -> None:
    for word in sensitive_words:
        normalized_word = word.strip()
        if normalized_word and normalized_word.casefold() in text.casefold():
            raise ContentPolicyError(normalized_word)
