"""Loads prompt templates from the .md files in this folder.

Edit the .md files to change wording -- no Python changes needed.
Placeholders look like {summary} and are filled with str.format().
"""

from functools import lru_cache
from pathlib import Path

PROMPTS_DIR = Path(__file__).parent


@lru_cache(maxsize=None)
def _read(name: str) -> str:
    return (PROMPTS_DIR / f"{name}.md").read_text(encoding="utf-8").strip()


def load_prompt(name: str, **values: str) -> str:
    """Return prompt `name` with {placeholders} filled from `values`."""
    template = _read(name)
    return template.format(**values) if values else template
