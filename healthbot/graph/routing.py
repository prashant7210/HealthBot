"""Conditional-edge functions: look at the state, return the name of the next node."""

from healthbot.graph.nodes.search import parse_search_results
from healthbot.graph.state import HealthBotState


def route_by_category(state: HealthBotState) -> str:
    """After classify_topic: only health topics are searched."""
    category = state.get("category")
    if category == "emergency":
        return "emergency_notice"
    if category != "health":
        return "reject_topic"
    return "search_agent"


def route_after_search(state: HealthBotState) -> str:
    """After Tavily: summarize if we got results, otherwise tell the patient."""
    return "summarize" if parse_search_results(state) else "search_failed"


def route_after_quiz(state: HealthBotState) -> str:
    """After generate_quiz: the first round waits for "ready"; later rounds start right away."""
    return "ready_check" if state.get("quiz_round", 1) <= 1 else "collect_answers"


def route_after_continue(state: HealthBotState) -> str:
    """After ask_continue: more questions, reset for a new topic, or end."""
    action = state.get("next_action")
    if action == "more":
        return "generate_quiz"
    if action == "new":
        return "reset_state"
    return "end"
