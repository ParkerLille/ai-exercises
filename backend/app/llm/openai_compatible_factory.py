from langchain_openai import ChatOpenAI

from app.core.config import Settings, get_settings
from app.core.errors import AppError


def create_chat_model(settings: Settings | None = None) -> ChatOpenAI:
    config = settings or get_settings()
    if not config.llm_api_key.strip() or not config.llm_quiz_model.strip():
        raise AppError(5001, "LLM 配置不完整", 500)

    return ChatOpenAI(
        model=config.llm_quiz_model,
        base_url=config.llm_base_url,
        api_key=config.llm_api_key,
        timeout=config.llm_timeout_seconds,
        max_retries=config.llm_max_retries,
    )


def create_report_chat_model(settings: Settings | None = None) -> ChatOpenAI:
    config = settings or get_settings()
    model = config.llm_report_model.strip() or config.llm_quiz_model.strip()
    if not config.llm_api_key.strip() or not model:
        raise AppError(5001, "LLM 配置不完整", 500)

    return ChatOpenAI(
        model=model,
        base_url=config.llm_base_url,
        api_key=config.llm_api_key,
        timeout=config.llm_timeout_seconds,
        max_retries=config.llm_max_retries,
    )
