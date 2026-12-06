"""Text-mode HealthBot for the terminal"""

import textwrap

from healthbot.core import settings
from healthbot.services.session import SessionService, Turn
from healthbot.visuals import text_tree

LETTERS = settings.OPTION_LETTERS


def _print_block(title: str, body: str) -> None:
    print(f"\n=== {title} ===")
    for paragraph in body.split("\n"):
        print(textwrap.fill(paragraph, width=100) if paragraph.strip() else "")


def _show(turn: Turn) -> None:
    """Print whatever content belongs to the step we are paused at."""
    v = turn.values
    if turn.kind == "topic" and v.get("notice"):
        print(f"\n⚠️  {v['notice']}")
    elif turn.kind == "ready":
        _print_block(f"About: {v['topic']}", v["summary"])
        if v.get("visual"):
            print("\n" + text_tree(v["visual"]))
        if v.get("sources"):
            print("\nSources:")
            for s in v["sources"]:
                print(f"  - {s['title']}: {s['url']}")
    elif turn.kind == "continue" and turn.prompt == settings.CONTINUE_PROMPT:
        _print_block(f"Your grade: {v['grade']} ({v['score']}/{len(v['results'])})", v["justification"])
        for i, r in enumerate(v["results"], start=1):
            mark = "✅" if r["correct"] else "❌"
            print(f"\n{mark} Q{i}. {r['question']}")
            print(f"   Your answer: {r['chosen'] or '-'} | Correct answer: {r['answer']}. "
                  f"{r['options'][LETTERS.index(r['answer'])]}")
            if not r["correct"]:
                print(f"   Why: {r['explanation']}")
                print(f'   From your summary: "{r["citation"]}"')


def _ask_quiz(questions: list[dict]) -> list[str]:
    """Show each MCQ and collect one valid letter per question with input()."""
    print("\n=== Comprehension check ===")
    answers = []
    for i, q in enumerate(questions, start=1):
        print(f"\nQ{i}. {q['question']}")
        for letter, option in zip(LETTERS, q["options"]):
            print(f"   {letter}. {option}")
        while True:
            choice = input(f"Your answer for Q{i} (A-D): ").strip().upper()
            if choice in LETTERS:
                answers.append(choice)
                break
            print("Please type A, B, C or D.")
    return answers


def run_cli(service: SessionService | None = None) -> None:
    """Run one interactive HealthBot session"""
    service = service or SessionService()
    print(f"\nWelcome to HealthBot!\n{settings.DISCLAIMER}")
    turn = service.start()

    while not turn.ended:
        _show(turn)

        if turn.kind == "answer":
            answers = _ask_quiz(turn.payload["questions"])
            print("\nGrading your answers...")
            turn = service.submit(answers)
            continue

        reply = input(turn.prompt + " ")
        if turn.kind == "topic":
            print("\nChecking your topic and searching trusted medical sources...")

        if turn.kind == "continue":
            choice = reply.strip().lower()
            if choice in settings.MORE_WORDS:
                print("\nPreparing new questions...")
            elif choice in settings.NEW_TOPIC_WORDS:
                turn = service.new_topic()  # state reset + fresh thread
                print("\n(Previous topic cleared.)")
                continue
            elif choice in settings.EXIT_WORDS:
                turn = service.end()
                continue
        turn = service.submit(reply)

    print(f"\n{settings.GOODBYE_MESSAGE}")
