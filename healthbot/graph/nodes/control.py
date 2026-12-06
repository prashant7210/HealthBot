"""Step 12: reset the state before a new topic (patient privacy + accuracy)."""

from langchain_core.messages import RemoveMessage
from langgraph.graph.message import REMOVE_ALL_MESSAGES

from healthbot.graph.state import HealthBotState


def reset_state(state: HealthBotState) -> dict:
    """Wipe every piece of topic data, including the whole message history."""
    return {
        "messages": [RemoveMessage(id=REMOVE_ALL_MESSAGES)],
        "notice": None,
        "topic": None,
        "category": None,
        "sources": [],
        "summary": None,
        "visual": None,
        "quiz_round": 0,
        "quiz_questions": [],
        "asked_questions": [],
        "patient_answers": [],
        "results": [],
        "score": 0,
        "grade": None,
        "justification": None,
        "next_action": None,
    }
