"""SessionService: the ONE place that starts, resumes and resets sessions"""

import uuid
from dataclasses import dataclass, field
from typing import Any, Optional

from langgraph.types import Command

from healthbot.graph.builder import build_graph


@dataclass
class Turn:
    """What the UI needs to know after each step."""

    kind: Optional[str]  # what the graph waits for: "topic" | "ready" | "answer" | "continue" | None
    prompt: Optional[str]  # text to show with the input widget
    values: dict[str, Any] = field(default_factory=dict)  # current graph state
    ended: bool = False  # True when the graph reached END
    payload: dict[str, Any] = field(default_factory=dict)  # extra data, e.g. quiz questions


class SessionService:
    def __init__(self, graph=None):
        self.graph = graph or build_graph()
        self.thread_id: Optional[str] = None

    # ---- helpers -------------------------------------------------------------
    @property
    def _config(self) -> dict:
        return {
            "configurable": {"thread_id": self.thread_id},
            "recursion_limit": 100,
        }

    def _delete_thread(self) -> None:
        """Remove every saved checkpoint of the current thread."""
        if self.thread_id and self.graph.checkpointer is not None:
            self.graph.checkpointer.delete_thread(self.thread_id)

    def current(self) -> Turn:
        """Read the paused state and tell the UI what is being waited for."""
        snapshot = self.graph.get_state(self._config)
        if snapshot.interrupts:
            payload = snapshot.interrupts[0].value
            return Turn(
                kind=payload["kind"],
                prompt=payload["prompt"],
                values=snapshot.values,
                payload=payload,
            )
        return Turn(kind=None, prompt=None, values=snapshot.values, ended=not snapshot.next)

    # ---- public API ------------------------------------------------------------
    def start(self) -> Turn:
        """Start a new session on a fresh thread; pauses at ask_topic."""
        self.thread_id = str(uuid.uuid4())
        self.graph.invoke({"messages": []}, self._config)
        return self.current()

    def submit(self, reply: Any) -> Turn:
        """Resume the graph with the patient's reply and run until the next pause.

        `reply` is usually text; for the quiz it is a list of letters, e.g. ["A", "C", ...].
        """
        self.graph.invoke(Command(resume=reply), self._config)
        return self.current()

    def new_topic(self) -> Turn:
        """Answer 'new' at the continue question: the graph runs reset_state,
        then we also delete the old thread's checkpoints and start a fresh thread."""
        self.graph.invoke(Command(resume="new"), self._config)
        self._delete_thread()
        return self.start()

    def end(self) -> Turn:
        """Answer 'exit': the graph reaches END, then the thread is deleted."""
        self.graph.invoke(Command(resume="exit"), self._config)
        turn = self.current()
        self._delete_thread()
        return Turn(kind=None, prompt=None, values={}, ended=True) if turn.ended else turn
