"""Step 3: summarize the Tavily results into 3-4 patient-friendly paragraphs."""

from langchain_core.messages import HumanMessage

from healthbot.core import settings
from healthbot.graph.nodes.search import parse_search_results
from healthbot.graph.state import HealthBotState
from healthbot.llm import client
from healthbot.prompts.loader import load_prompt


def format_results(results: list[dict]) -> str:
    """Turn the result list into numbered text blocks for the prompt."""
    blocks = []
    for i, r in enumerate(results, start=1):
        title = r.get("title") or r.get("url", "")
        blocks.append(f"[{i}] {title}\nURL: {r.get('url', '')}\n{r['content']}")
    return "\n\n".join(blocks)


def summarize(state: HealthBotState) -> dict:
    results = parse_search_results(state)
    search_results = format_results(results)
    sources = [{"title": r.get("title") or r.get("url", ""), "url": r.get("url", "")} for r in results]

    prompt = load_prompt("summarize", topic=state["topic"], search_results=search_results)
    response = client.get_llm(settings.MAX_TOKENS_SUMMARY).invoke([HumanMessage(content=prompt)])

    return {
        "sources": sources,
        "summary": response.content,
        "messages": [response],
    }
