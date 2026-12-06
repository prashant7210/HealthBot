"""Search step: the OpenAI model calls the Tavily tool."""

import json

from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langgraph.prebuilt import ToolNode

from healthbot.core import settings
from healthbot.graph.state import HealthBotState
from healthbot.llm import client
from healthbot.prompts.loader import load_prompt
from healthbot.tools.tavily_search import get_search_tool


def search_agent(state: HealthBotState) -> dict:
    """Ask the model to call Tavily for the patient's topic."""
    tool = get_search_tool()
    llm_with_tools = client.get_llm(settings.MAX_TOKENS_SEARCH).bind_tools(
        [tool], tool_choice=tool.name
    )
    query = state["topic"]
    ai_message = llm_with_tools.invoke(
        [
            SystemMessage(content=load_prompt("search_system")),
            HumanMessage(content=f"Patient topic: {query}"),
        ]
    )
    return {"messages": [ai_message]}


def build_tool_node() -> ToolNode:
    """The node that actually runs the Tavily search."""
    return ToolNode([get_search_tool()], handle_tool_errors=True)


def parse_search_results(state: HealthBotState) -> list[dict]:
    """Read the latest Tavily ToolMessage and return a list of result dicts."""
    tool_message = next(
        (m for m in reversed(state.get("messages", [])) if isinstance(m, ToolMessage)),
        None,
    )
    if tool_message is None or getattr(tool_message, "status", "success") == "error":
        return []

    content = tool_message.content
    if isinstance(content, str):
        try:
            content = json.loads(content)
        except json.JSONDecodeError:
            return []
    if not isinstance(content, list):
        return []
    return [r for r in content if isinstance(r, dict) and r.get("content")]
