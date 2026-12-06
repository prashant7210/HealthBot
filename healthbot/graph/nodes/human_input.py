"""Nodes that wait for the patient.

Each node calls `interrupt(...)`, which PAUSES the graph. The CLI (terminal or
notebook) shows the prompt, collects the reply, and resumes the graph with
`Command(resume=reply)`. The reply becomes the return value of `interrupt`.

The "kind" in the payload tells the CLI what to ask for.
"""

from langchain_core.messages import HumanMessage
from langgraph.types import interrupt

from healthbot.core import settings
from healthbot.graph.state import HealthBotState


def ask_topic(state: HealthBotState) -> dict:
    """Ask which health topic the patient wants to learn about."""
    reply = interrupt({"kind": "topic", "prompt": settings.ASK_TOPIC_PROMPT})
    topic = str(reply).strip()
    return {
        "topic": topic,
        "notice": None,  # clear any earlier rejection message
        "messages": [HumanMessage(content=f"I want to learn about: {topic}")],
    }


def ready_check(state: HealthBotState) -> dict:
    """Wait until the patient says they are ready for the quiz."""
    interrupt({"kind": "ready", "prompt": settings.READY_PROMPT})
    return {}


def parse_answers(reply) -> list[str]:
    """Accept a list like ["A", "c"] or a string like "A C B D A" / "a,c,b,d,a"."""
    items = reply if isinstance(reply, list) else str(reply).replace(",", " ").split()
    return [str(x).strip().upper()[:1] for x in items]


def collect_answers(state: HealthBotState) -> dict:
    """Collect the patient's answers to ALL questions of this round at once."""
    questions = [
        {"question": q["question"], "options": q["options"]}  # answer key is NOT sent to the UI
        for q in state["quiz_questions"]
    ]
    reply = interrupt({"kind": "answer", "prompt": settings.ANSWER_PROMPT, "questions": questions})
    answers = parse_answers(reply)
    return {
        "patient_answers": answers,
        "messages": [HumanMessage(content=f"My answers: {', '.join(answers)}")],
    }


def ask_continue(state: HealthBotState) -> dict:
    """Ask if the patient wants more questions, a new topic, or to exit. Re-asks on unclear input."""
    prompt = settings.CONTINUE_PROMPT
    while True:
        reply = str(interrupt({"kind": "continue", "prompt": prompt})).strip().lower()
        if reply in settings.MORE_WORDS:
            return {"next_action": "more"}
        if reply in settings.NEW_TOPIC_WORDS:
            return {"next_action": "new"}
        if reply in settings.EXIT_WORDS:
            return {"next_action": "exit"}
        prompt = settings.CONTINUE_RETRY_PROMPT
