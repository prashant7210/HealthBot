"""Pick the summary's key points for a visual overview.

The CLI prints them as an "at a glance" tree (healthbot/visuals.py). The model
only picks short phrases; the tree itself is drawn in code.

Runs IN PARALLEL with generate_quiz (both start right after summarize), so it
adds no waiting time for the patient.
"""

from langchain_core.messages import HumanMessage

from healthbot.core import settings
from healthbot.graph.state import HealthBotState, TopicVisual
from healthbot.llm import client
from healthbot.prompts.loader import load_prompt


def build_visual(state: HealthBotState) -> dict:
    prompt = load_prompt("build_visual", topic=state["topic"], summary=state["summary"])
    try:
        llm = client.get_llm(settings.MAX_TOKENS_VISUAL).with_structured_output(TopicVisual)
        visual: TopicVisual = llm.invoke([HumanMessage(content=prompt)])
    except Exception:
        return {"visual": None}

    sections = [
        {"title": s.title, "points": [p.strip().rstrip(".") for p in s.points if p.strip()][:4]}
        for s in visual.sections
        if s.points
    ]
    return {"visual": {"topic": state["topic"], "sections": sections} if sections else None}
