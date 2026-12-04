"""Unit tests for the usage receipt format."""

from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from dabgw.spec.receipts import UsageReceipt, channel_secret_variable

START = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
END = datetime(2026, 1, 1, 12, 1, tzinfo=UTC)


def _receipt(**overrides):
    fields = {
        "id": "r1",
        "channel": "surf",
        "provider": "toy-repo",
        "collection": "open-data",
        "client_id": "bot-1",
        "token_jti": "tok-1",
        "files_served": 2,
        "bytes_served": 2048,
        "period_start": START,
        "period_end": END,
    }
    fields.update(overrides)
    return UsageReceipt(**fields)


def test_receipt_with_period_end_before_start_is_invalid():
    # Act / Assert
    with pytest.raises(ValidationError, match="period_end"):
        _receipt(period_start=END, period_end=START)


def test_receipt_with_negative_count_is_invalid():
    # Act / Assert
    with pytest.raises(ValidationError):
        _receipt(files_served=-1)


def test_receipt_ignores_fields_it_does_not_know():
    # Act
    receipt = UsageReceipt.model_validate({**_receipt().model_dump(), "purpose": "ai-train"})

    # Assert
    assert receipt == _receipt()


def test_receipt_without_token_carries_declared_agent_and_no_client():
    # Act
    receipt = _receipt(client_id=None, token_jti=None, declared_agent="GPTBot")

    # Assert
    assert (receipt.client_id, receipt.token_jti, receipt.declared_agent) == (None, None, "GPTBot")


def test_receipt_with_declared_agent_not_a_listed_ai_bot_is_invalid():
    # Act / Assert: the gateway reports declared agents by name, so only listed names
    with pytest.raises(ValidationError, match="declared_agent"):
        _receipt(client_id=None, token_jti=None, declared_agent="<script>")


def test_receipt_with_token_has_no_declared_agent_by_default():
    # Act / Assert
    assert _receipt().declared_agent is None


@pytest.mark.parametrize(
    "overrides",
    [
        {"client_id": None},
        {"token_jti": None},
        {"declared_agent": "GPTBot"},
    ],
)
def test_receipt_mixing_token_and_anonymous_fields_is_invalid(overrides):
    # Act / Assert
    with pytest.raises(ValidationError, match="token"):
        _receipt(**overrides)


@pytest.mark.parametrize(
    ("channel", "variable"),
    [("surf", "DABGW_CHANNEL_SECRET_SURF"), ("eu-mirror.1", "DABGW_CHANNEL_SECRET_EU_MIRROR_1")],
)
def test_channel_secret_variable_is_upper_case_with_underscores(channel, variable):
    # Act / Assert
    assert channel_secret_variable(channel) == variable
