from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_core.language_models import BaseChatModel
from src.config import settings, logger


def get_primary_llm(temperature: float | None = None) -> BaseChatModel:
    """
    Returns the primary LLM (OpenAI GPT-4o).
    Uses LangChain's ChatOpenAI which wraps the OpenAI API cleanly.
    """
    temp = temperature if temperature is not None else settings.llm_temperature
    logger.debug(f"[LLM] Loading primary: {settings.primary_llm_model}")
    return ChatOpenAI(
        model=settings.primary_llm_model,
        temperature=temp,
        max_tokens=settings.llm_max_tokens,
        api_key=settings.openai_api_key,
    )


def get_fallback_llm(temperature: float | None = None) -> BaseChatModel:
    """
    Returns the fallback LLM (Anthropic Claude).
    Automatically used if primary fails — important for production reliability.
    """
    temp = temperature if temperature is not None else settings.llm_temperature
    logger.debug(f"[LLM] Loading fallback: {settings.fallback_llm_model}")
    return ChatAnthropic(
        model=settings.fallback_llm_model,
        temperature=temp,
        max_tokens=settings.llm_max_tokens,
        api_key=settings.anthropic_api_key,
    )


def get_llm_with_fallback(temperature: float | None = None) -> BaseChatModel:
    """
    Returns primary LLM with fallback configured via LangChain's .with_fallbacks().
    This is the recommended way to use LLMs in this project.

    Usage:
        llm = get_llm_with_fallback()
        response = await llm.ainvoke("your prompt")
    """
    primary = get_primary_llm(temperature)
    fallback = get_fallback_llm(temperature)
    return primary.with_fallbacks([fallback])
