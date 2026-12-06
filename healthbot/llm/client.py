"""OpenAI chat model factory.

Clients are cached so they are created once and reused (saves time on every call).
"""

from functools import lru_cache

from langchain_openai import ChatOpenAI

from healthbot.core import settings
from healthbot.core.config import load_config


@lru_cache(maxsize=None)
def get_llm(max_tokens: int, temperature: float = settings.TEMPERATURE) -> ChatOpenAI:
    """Return a cached ChatOpenAI client with the given output-token limit."""
    load_config()
    return ChatOpenAI(
        model=settings.MODEL_NAME,
        temperature=temperature,
        max_tokens=max_tokens,
    )