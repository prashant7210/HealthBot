"""Loads API keys from config.env"""

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIG_FILE = PROJECT_ROOT / "config.env"

REQUIRED_KEYS = ("OPENAI_API_KEY", "TAVILY_API_KEY")


def load_config() -> None:
    """Load config.env and make sure both API keys are set."""
    load_dotenv(CONFIG_FILE, override=True)
    missing = [key for key in REQUIRED_KEYS if not os.getenv(key)]
    assert not missing, (
        f"Missing {', '.join(missing)}. Copy config.env.example to config.env "
        "and add your keys."
    )
