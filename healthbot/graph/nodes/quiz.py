"""Create a round of multiple-choice questions from the summary only"""

import random
import re
from difflib import SequenceMatcher

from langchain_core.messages import AIMessage, HumanMessage

from healthbot.core import settings
from healthbot.graph.state import MCQ, HealthBotState, Quiz
from healthbot.llm import client
from healthbot.prompts.loader import load_prompt

LETTERS = settings.OPTION_LETTERS


def shuffle_options(mcq: MCQ, rng: random.Random) -> dict:
    """LLMs often put the right answer in the same position, so we shuffle the
    options ourselves and update the answer letter to match."""
    correct_text = mcq.options[LETTERS.index(mcq.answer)]
    options = list(mcq.options)
    rng.shuffle(options)
    return {
        "question": mcq.question,
        "options": options,
        "answer": LETTERS[options.index(correct_text)],
        "explanation": mcq.explanation,
        "citation": mcq.citation,
    }


def _correct(mcq: MCQ) -> str:
    return mcq.options[LETTERS.index(mcq.answer)]


def _normalize(text: str) -> str:
    return re.sub(r"[^\w ]", "", text.casefold()).strip()


def fact_key(question: str, correct_answer: str) -> str:
    """What a question tests = its wording + its correct answer.
    e.g. "What can trigger asthma symptoms? -> Pollen and dust"."""
    return f"{question} -> {correct_answer}"


def similarity(key: str, previous: list[str]) -> float:
    """0-1: how close this question+answer is to the closest one already asked."""
    k = _normalize(key)
    if not k:  # nothing comparable (e.g. only punctuation): never call it a repeat
        return 0.0
    return max(
        (SequenceMatcher(None, k, p).ratio() for p in map(_normalize, previous) if p),
        default=0.0,
    )


def is_repeat(key: str, previous: list[str]) -> bool:
    """True if this question+answer is (almost) the same as one already asked.
    Comparing the answer too keeps similar-looking but different questions,
    e.g. "What can TRIGGER asthma?" vs "What can RELIEVE asthma?"."""
    return similarity(key, previous) >= settings.QUIZ_SIMILARITY_LIMIT


def select_questions(candidates: list[MCQ], asked: list[str]) -> list[MCQ]:
    """Pick up to QUIZ_SIZE well-formed questions, new ones first.

    A question counts as new if it repeats neither an earlier round (`asked`)
    nor a question already picked for THIS round.
    """
    well_formed = [q for q in candidates if len(q.options) == len(LETTERS)]
    new: list[MCQ] = []
    for q in well_formed:
        seen = asked + [fact_key(n.question, _correct(n)) for n in new]
        if not is_repeat(fact_key(q.question, _correct(q)), seen):
            new.append(q)
    # A short summary can run out of fresh facts after a few rounds. To still
    # give a full round, top up with the LEAST similar of the remaining candidates.
    rest = sorted(
        (q for q in well_formed if q not in new),
        key=lambda q: similarity(fact_key(q.question, _correct(q)), asked),
    )
    return (new + rest)[: settings.QUIZ_SIZE]


def format_quiz(questions: list[dict]) -> str:
    """Plain-text version of the quiz (stored in the message history)."""
    lines = []
    for i, q in enumerate(questions, start=1):
        lines.append(f"Q{i}. {q['question']}")
        lines += [f"   {letter}. {opt}" for letter, opt in zip(LETTERS, q["options"])]
    return "\n".join(lines)


def generate_quiz(state: HealthBotState) -> dict:
    asked = state.get("asked_questions") or []
    first_round = not asked

    # Later rounds: a few extra candidates + more creativity, so that after
    # removing repeats we still have a full set of NEW questions.
    n_candidates = settings.QUIZ_SIZE + (0 if first_round else settings.QUIZ_EXTRA_CANDIDATES)
    temperature = settings.TEMPERATURE if first_round else settings.QUIZ_MORE_TEMPERATURE

    prompt = load_prompt(
        "generate_quiz",
        quiz_size=str(n_candidates),
        summary=state["summary"],
        previous_questions="\n".join(f"- {q}" for q in asked) if asked else "(none)",
    )
    generator = client.get_llm(settings.MAX_TOKENS_QUIZ, temperature).with_structured_output(Quiz)

    # Try twice: a malformed answer (e.g. every question with 3 options) must never turn into an empty quiz.
    selected: list[MCQ] = []
    for _ in range(2):
        quiz: Quiz = generator.invoke([HumanMessage(content=prompt)])
        selected = select_questions(quiz.questions, asked)
        if selected:
            break
    if not selected:
        raise ValueError("The model did not return any valid multiple-choice questions.")

    rng = random.Random()
    questions = [shuffle_options(q, rng) for q in selected]

    return {
        "quiz_round": (state.get("quiz_round") or 0) + 1,
        "quiz_questions": questions,
        "asked_questions": asked + [fact_key(q.question, _correct(q)) for q in selected],
        "messages": [AIMessage(content=format_quiz(questions))],
    }
