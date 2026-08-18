import pytest

from app.utils.content_filter import ContentPolicyError
from app.utils.text_cleaner import clean_user_input


def test_clean_user_input_normalizes_whitespace_without_changing_content():
    assert clean_user_input("  学习\n\n Python\t基础 ") == "学习 Python 基础"


def test_clean_user_input_rejects_empty_or_oversized_input():
    with pytest.raises(ValueError):
        clean_user_input(" \n\t")
    with pytest.raises(ValueError):
        clean_user_input("a" * 2001)


def test_clean_user_input_raises_content_policy_error_for_configured_word():
    with pytest.raises(ContentPolicyError):
        clean_user_input("请讲解赌博相关内容", sensitive_words={"赌博"})
