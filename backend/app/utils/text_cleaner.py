import re
from collections.abc import Iterable

from app.core.config import get_settings
from app.utils.content_filter import enforce_content_policy, parse_sensitive_words


MAX_USER_INPUT_LENGTH = 2000


def clean_user_input(
    user_input: str,
    sensitive_words: Iterable[str] | None = None,
) -> str:
    cleaned = re.sub(r"\s+", " ", user_input).strip()
    if not cleaned:
        raise ValueError("用户输入不能为空")
    if len(cleaned) > MAX_USER_INPUT_LENGTH:
        raise ValueError(f"用户输入不能超过 {MAX_USER_INPUT_LENGTH} 个字符")

    configured_words = (
        sensitive_words
        if sensitive_words is not None
        else parse_sensitive_words(get_settings().sensitive_words)
    )
    enforce_content_policy(cleaned, configured_words)
    return cleaned
