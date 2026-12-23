
import pytest

from src.jaksor.config import load_config


def test_load_valid_config():
    env = {
        "TELEGRAM_BOT_TOKEN": "test_token_123",
        "ALLOWED_USER_IDS": "123456789,987654321",
    }

    config = load_config(env)

    assert config.telegram_bot_token == "test_token_123"
    assert config.allowed_user_ids == frozenset(
        {123456789, 987654321}
    )


def test_missing_bot_token():
    env = {"ALLOWED_USER_IDS": "123456789"}

    with pytest.raises(ValueError):
        load_config(env)


def test_missing_allowed_user_ids():
    env = {"TELEGRAM_BOT_TOKEN": "test_token_123"}

    with pytest.raises(ValueError):
        load_config(env)


def test_invalid_user_id():
    env = {
        "TELEGRAM_BOT_TOKEN": "test_token_123",
        "ALLOWED_USER_IDS": "abc",
    }

    with pytest.raises(ValueError):
        load_config(env)


def test_negative_user_id():
    env = {
        "TELEGRAM_BOT_TOKEN": "test_token_123",
        "ALLOWED_USER_IDS": "-123",
    }

    with pytest.raises(ValueError):
        load_config(env)


def test_empty_user_id():
    env = {
        "TELEGRAM_BOT_TOKEN": "test_token_123",
        "ALLOWED_USER_IDS": "123456789,,987654321",
    }

    with pytest.raises(ValueError):
        load_config(env)

def test_whitespace_bot_token():
    env = {
        "TELEGRAM_BOT_TOKEN": "   ",
        "ALLOWED_USER_IDS": "123456789",
    }

    with pytest.raises(ValueError):
        load_config(env)


def test_placeholder_bot_token():
    env = {
        "TELEGRAM_BOT_TOKEN": "your_bot_token_here",
        "ALLOWED_USER_IDS": "123456789",
    }

    with pytest.raises(ValueError):
        load_config(env)