"""Fixtures shared by the gateway's unit tests."""

import pytest

from dabgw.gateway.application.ledger import Ledger


@pytest.fixture
def ledger():
    return Ledger()
