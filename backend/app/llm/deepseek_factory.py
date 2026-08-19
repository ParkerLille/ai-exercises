from pathlib import Path

from dotenv import load_dotenv
from langchain_deepseek import ChatDeepSeek


ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


def _load_deepseek_environment() -> None:
    load_dotenv(ENV_FILE)


def create_chat_model() -> ChatDeepSeek:
    _load_deepseek_environment()
    return ChatDeepSeek(model="deepseek-v4-flash")


def create_report_chat_model() -> ChatDeepSeek:
    _load_deepseek_environment()
    return ChatDeepSeek(model="deepseek-v4-flash")
