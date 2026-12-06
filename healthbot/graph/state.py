"""The shared state (the bot's memory for ONE topic) and structured-output schemas."""

from typing import Annotated, Literal, Optional

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field
from typing_extensions import TypedDict


class HealthBotState(TypedDict, total=False):
    # Full conversation history: topic, tool call, tool results, summary, quiz, answers, grade
    messages: Annotated[list[AnyMessage], add_messages]
    notice: Optional[str]  # rejection/emergency/search-failed text to show the patient

    topic: Optional[str]  # raw text the patient typed
    category: Optional[str]  # health/not_health/emergency

    sources: list[dict]  # [{"title": ..., "url": ...}]
    summary: Optional[str]
    visual: Optional[dict]  # key points for the "at a glance" overview (from the summary)

    # Quiz
    quiz_round: int  # 1 for the first round, +1 each time the patient asks for more
    quiz_questions: list[dict]  # current round: question, options, answer, explanation, citation
    asked_questions: list[str]  # "question -> correct answer" for every question asked (avoids repeats)
    patient_answers: list[str]  # letters chosen by the patient

    # Result of the current round
    results: list[dict]  # per question: question, options, chosen, answer, correct, explanation, citation
    score: int  # number of correct answers
    grade: Optional[str]  # A-F
    justification: Optional[str]

    next_action: Optional[str]  # "more" / "new" / "exit"


class TopicClassification(BaseModel):
    """Output of the topic classifier (guardrail)."""

    category: Literal["health", "not_health", "emergency"]
    reason: str = Field(description="One short sentence explaining the decision")


class VisualSection(BaseModel):
    """One branch of the overview, e.g. Symptoms -> [cough, wheezing]."""

    title: Literal["What it is", "Causes & risks", "Symptoms", "Treatment", "Self-care", "See a doctor if"]
    points: list[str] = Field(description="2-4 very short phrases (max 6 words each) from the summary")


class TopicVisual(BaseModel):
    """Output of the visual builder: the summary's key points, grouped."""

    sections: list[VisualSection]


class MCQ(BaseModel):
    """One multiple-choice question."""

    question: str
    options: list[str] = Field(description="Exactly 4 answer options, WITHOUT 'A.'/'B.' prefixes")
    answer: Literal["A", "B", "C", "D"] = Field(description="Letter of the correct option")
    explanation: str = Field(description="One sentence explaining why the answer is correct")
    citation: str = Field(description="One sentence copied word-for-word from the summary that proves the answer")


class Quiz(BaseModel):
    """Output of the quiz generator."""

    questions: list[MCQ]
