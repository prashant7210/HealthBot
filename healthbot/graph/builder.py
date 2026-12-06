"""Builds the HealthBot LangGraph: nodes (steps) + edges (arrows)."""

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from healthbot.graph import routing
from healthbot.graph.nodes.control import reset_state
from healthbot.graph.nodes.grading import grade_answer
from healthbot.graph.nodes.guardrail import classify_topic, emergency_notice, reject_topic, search_failed
from healthbot.graph.nodes.human_input import ask_continue, ask_topic, collect_answers, ready_check
from healthbot.graph.nodes.quiz import generate_quiz
from healthbot.graph.nodes.search import build_tool_node, search_agent
from healthbot.graph.nodes.summarize import summarize
from healthbot.graph.nodes.visual import build_visual
from healthbot.graph.state import HealthBotState


def build_graph(checkpointer=None):
    """Create and compile the graph.

    The checkpointer stores paused sessions (needed for `interrupt`). It is
    in memory only, so nothing about the patient is written to disk.
    """
    g = StateGraph(HealthBotState)

    # ---- Nodes -------------------------------------------------------------
    g.add_node("ask_topic", ask_topic)
    g.add_node("classify_topic", classify_topic)
    g.add_node("reject_topic", reject_topic)
    g.add_node("emergency_notice", emergency_notice)
    g.add_node("search_agent", search_agent)
    g.add_node("tavily_tools", build_tool_node())
    g.add_node("search_failed", search_failed)
    g.add_node("summarize", summarize)
    g.add_node("generate_quiz", generate_quiz)
    g.add_node("build_visual", build_visual)
    g.add_node("ready_check", ready_check)
    g.add_node("collect_answers", collect_answers)
    g.add_node("grade_answer", grade_answer)
    g.add_node("ask_continue", ask_continue)
    g.add_node("reset_state", reset_state)

    # ---- Edges -------------------------------------------------------------
    g.add_edge(START, "ask_topic")
    g.add_edge("ask_topic", "classify_topic")
    g.add_conditional_edges(
        "classify_topic",
        routing.route_by_category,
        ["search_agent", "reject_topic", "emergency_notice"],
    )
    g.add_edge("reject_topic", "ask_topic")
    g.add_edge("emergency_notice", "ask_topic")

    # Search -> summary (only if Tavily found something)
    g.add_edge("search_agent", "tavily_tools")
    g.add_conditional_edges(
        "tavily_tools", 
        routing.route_after_search, 
        ["summarize", "search_failed"]
    )
    g.add_edge("search_failed", "ask_topic")

    # Learn -> quiz -> grade (first quiz is prepared before the "ready?").
    g.add_edge("summarize", "generate_quiz")
    # The visual overview is built IN PARALLEL with the first quiz.
    g.add_edge("summarize", "build_visual")
    g.add_edge("build_visual", END)
    g.add_conditional_edges(
        "generate_quiz", 
        routing.route_after_quiz, 
        ["ready_check", "collect_answers"]
    )
    g.add_edge("ready_check", "collect_answers")
    g.add_edge("collect_answers", "grade_answer")
    g.add_edge("grade_answer", "ask_continue")

    # More questions (same topic), new topic (after a full reset), or exit
    g.add_conditional_edges(
        "ask_continue",
        routing.route_after_continue,
        {"generate_quiz": "generate_quiz", "reset_state": "reset_state", "end": END},
    )
    g.add_edge("reset_state", "ask_topic")

    return g.compile(checkpointer=checkpointer or InMemorySaver())
