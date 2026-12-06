"""Tavily web search tool (LangChain community tool), limited to trusted medical sites."""

import warnings
from functools import lru_cache

from langchain_core.tools import BaseTool

from healthbot.core import settings
from healthbot.core.config import load_config

# The project instructions require Tavily "via the LangChain community tool".
# LangChain marks it deprecated (on import, and again when the class is
# created), so we silence just those warnings, only around this tool.
with warnings.catch_warnings():
    warnings.simplefilter("ignore", DeprecationWarning)
    from langchain_community.tools.tavily_search import TavilySearchResults


@lru_cache(maxsize=1)
def get_search_tool() -> BaseTool:
    """Return a cached Tavily search tool."""
    load_config()
    with warnings.catch_warnings():
        # LangChainDeprecationWarning is a subclass of DeprecationWarning
        warnings.simplefilter("ignore", DeprecationWarning)
        return TavilySearchResults(
            max_results=settings.TAVILY_MAX_RESULTS,
            search_depth=settings.TAVILY_SEARCH_DEPTH,
            include_domains=settings.TRUSTED_DOMAINS,
        )
