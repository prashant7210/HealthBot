"""Step 9: grade the patient's multiple-choice answers.

The answer key, explanation and citation for every question were written by the
model from the summary ONLY (in generate_quiz). Grading compares the patient's
letters with that key, so it is instant and always consistent (no extra LLM call).
"""

from langchain_core.messages import AIMessage

from healthbot.core import settings
from healthbot.graph.state import HealthBotState


def letter_grade(score: int, total: int) -> str:
    """Map a score to A-F using settings.GRADE_THRESHOLDS."""
    fraction = score / total if total else 0.0
    for threshold, letter in settings.GRADE_THRESHOLDS:
        if fraction >= threshold:
            return letter
    return "F"


def grade_answer(state: HealthBotState) -> dict:
    questions = state["quiz_questions"]
    answers = state.get("patient_answers") or []

    results = []
    for i, q in enumerate(questions):
        chosen = answers[i] if i < len(answers) else None
        results.append({**q, "chosen": chosen, "correct": chosen == q["answer"]})

    score = sum(r["correct"] for r in results)
    total = len(results)
    grade = letter_grade(score, total)

    wrong = [r for r in results if not r["correct"]]
    if total == 0:  # safety net: generate_quiz should never produce an empty round
        grade = "-"
        justification = "There were no questions to grade this time. Please try more questions."
    elif not wrong:
        justification = (
            f"Excellent! You answered all {total} questions correctly, "
            "so you have a strong understanding of this topic."
        )
    else:
        justification = (
            f"You answered {score} of {total} questions correctly. "
            "Review the explanations below for the questions you missed. "
            "Each one quotes the part of your summary that has the answer."
        )

    return {
        "results": results,
        "score": score,
        "grade": grade,
        "justification": justification,
        "messages": [AIMessage(content=f"Grade: {grade} ({score}/{total})\n{justification}")],
    }
