"""Integration test: `just step` runs the crawler's steps one at a time.

Fixtures (in-process gateway and channel, fake origin) are in conftest.py.
"""

import json
from contextlib import nullcontext

import pytest

from dabgw.bots.checked_in import SessionState
from dabgw.bots.step import main

ORIGIN = "http://origin:8082"


@pytest.fixture
def step(client, tmp_path, monkeypatch, capsys):
    """Run one step command in tmp_path; returns what it printed, as JSON."""
    # Each run opens and closes its client; keep the shared one open.
    monkeypatch.setattr("dabgw.bots.step.httpx.Client", lambda **_: nullcontext(client))
    options = ["--dir", str(tmp_path), "--key-file", str(tmp_path / "crawler.key.pem")]

    def _step(*args: str):
        main([*options, *args])
        return json.loads(capsys.readouterr().out)

    return _step


def test_steps_one_by_one_fetch_a_file_from_the_channel(step, tmp_path):
    # Arrange
    started = step("start", ORIGIN, "open-data", "--limit", "2")
    for name in ("robots", "rsl", "metadata", "register", "token", "channel"):
        step(name)

    # Act
    printed = step("fetch")

    # Assert
    assert started["next"] == "just step robots"
    [fetched] = printed
    assert fetched["request"]["url"].startswith("http://bulk:8000/toy-repo/")
    assert fetched["response"]["status"] == 200
    lines = (tmp_path / "steps.jsonl").read_text().splitlines()
    assert [json.loads(line)["name"] for line in lines][-2:] == ["channel", "fetch"]


def test_step_out_of_order_exits_with_the_missing_step_and_keeps_the_session(step, tmp_path):
    # Arrange
    step("start", ORIGIN, "open-data")
    step("robots")

    # Act / Assert
    with pytest.raises(SystemExit, match="just step register"):
        step("token")
    assert SessionState.load(tmp_path / "session.json").rsl_url


@pytest.mark.parametrize(
    ("setup", "step_name", "missing"),
    [
        (False, "robots", "just step start"),
        (True, "fetch", "just step metadata"),
    ],
    ids=["no_session", "fetch_before_metadata"],
)
def test_step_refused_exits_naming_the_step_to_run_first(step, setup, step_name, missing):
    # Arrange
    if setup:
        step("start", ORIGIN, "open-data")

    # Act / Assert
    with pytest.raises(SystemExit, match=missing):
        step(step_name)
