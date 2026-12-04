"""Unit tests for reading a declared AI bot from a User-Agent."""

from dabgw.spec.agents import declared_ai_bot


def test_declared_ai_bot_name_in_any_case_returns_listed_name():
    # Arrange
    user_agent = "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; gptbot/1.2)"

    # Act
    name = declared_ai_bot(user_agent)

    # Assert
    assert name == "GPTBot"


def test_declared_ai_bot_browser_user_agent_returns_none():
    # Arrange
    user_agent = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) Safari/605.1.15"

    # Act
    name = declared_ai_bot(user_agent)

    # Assert
    assert name is None
