
"""
Jaksor - Application Configuration

Loads and validates environment variables required
by the Telegram bot.
"""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

from dotenv import load_dotenv


# Project root: Jaksor/
PROJECT_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Config:
    """Application configuration."""

    telegram_bot_token: str
    allowed_user_ids: frozenset[int]


def load_config(env: Mapping[str, str] | None = None) -> Config:
    """
    Load and validate application configuration.

    Args:
        env: Optional environment mapping, useful for testing.

    Returns:
        Config: Validated application configuration.

    Raises:
        ValueError: If required configuration is missing or invalid.
    """

    if env is None:
        load_dotenv(PROJECT_ROOT / ".env", override=False)
        env = os.environ

    # Load Telegram bot token
    token = env.get("TELEGRAM_BOT_TOKEN", "").strip()

    if not token or token == "your_bot_token_here":
        raise ValueError("TELEGRAM_BOT_TOKEN is missing or invalid.")

    # Load allowed Telegram user IDs
    raw_ids = env.get("ALLOWED_USER_IDS", "").strip()

    if not raw_ids:
        raise ValueError("ALLOWED_USER_IDS is required.")

    allowed_ids = set()

    try:
        for value in raw_ids.split(","):
            value = value.strip()

            if not value:
                raise ValueError("Empty user ID found.")

            user_id = int(value)

            if user_id <= 0:
                raise ValueError("Telegram user IDs must be positive.")

            allowed_ids.add(user_id)

    except ValueError as error:
        raise ValueError(
            f"Invalid ALLOWED_USER_IDS configuration: {error}"
        ) from error

    return Config(
        telegram_bot_token=token,
        allowed_user_ids=frozenset(allowed_ids),
    )
