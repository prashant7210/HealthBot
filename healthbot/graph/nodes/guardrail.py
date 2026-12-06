"""Only health-related topics are allowed through"""

from langchain_core.messages import AIMessage, HumanMessage, RemoveMessage, SystemMessage
from langgraph.graph.message import REMOVE_ALL_MESSAGES

from healthbot.core import settings
from healthbot.graph.state import HealthBotState, TopicClassification
from healthbot.llm import client
from healthbot.prompts.loader import load_prompt


def classify_topic(state: HealthBotState) -> dict:
    """Classify the topic as health / not_health / emergency."""
    if not state.get("topic"):
        return {"category": "not_health"}

    classifier = client.get_llm(settings.MAX_TOKENS_CLASSIFY).with_structured_output(TopicClassification)
    result: TopicClassification = classifier.invoke(
        [
            SystemMessage(content=load_prompt("classify_topic")),
            HumanMessage(content=state["topic"]),
        ]
    )
    return {"category": result.category}


def _notice(message: str) -> dict:
    """Show `message` and discard everything from this attempt, so the next
    topic starts clean."""
    return {
        "notice": message,
        "messages": [RemoveMessage(id=REMOVE_ALL_MESSAGES), AIMessage(content=message)],
    }


def reject_topic(state: HealthBotState) -> dict:
    """Topic is not about health: tell the patient and go back to ask_topic."""
    return _notice(settings.OFF_TOPIC_MESSAGE)


def emergency_notice(state: HealthBotState) -> dict:
    """Topic sounds like an emergency: point to emergency help, then go back to ask_topic."""
    return _notice(settings.EMERGENCY_MESSAGE)


def search_failed(state: HealthBotState) -> dict:
    """Tavily returned nothing usable: tell the patient and go back to ask_topic."""
    return _notice(settings.SEARCH_FAILED_MESSAGE)
