"""Integration tests: the demo's command line against the fake stack (conftest.py)."""

import io
import json
from functools import partial

import httpx
import pytest

from dabgw.demo.run import SCENES, main
from dabgw.demo.stack import Stack


@pytest.fixture
def run_demo(world, tmp_path, monkeypatch):
    # Time is a boundary: the world's clock moves only when the demo sleeps.
    monkeypatch.setattr(
        "dabgw.demo.run.Stack", partial(Stack, clock=world.clock, sleep=world.sleep)
    )

    def _run(*argv: str) -> tuple[int, str]:
        out = io.StringIO()
        code = main(
            ["--root", str(tmp_path), "--results", str(tmp_path / "results.json"), *argv],
            transport=httpx.MockTransport(world.handle),
            runner=world.run,
            out=out,
        )
        return code, out.getvalue()

    return _run


def test_main_runs_every_scene_and_writes_the_numbers(run_demo, tmp_path):
    # Act
    code, shown = run_demo()

    # Assert
    results = json.loads((tmp_path / "results.json").read_text())
    assert code == 0
    assert [s["id"] for s in results["scenes"]] == list(SCENES)
    assert shown


def test_main_only_runs_the_named_scenes_in_that_order(run_demo, tmp_path):
    # Act
    code, _ = run_demo("--only", "f1, s4")

    # Assert
    results = json.loads((tmp_path / "results.json").read_text())
    assert [s["id"] for s in results["scenes"]] == ["F1", "S4"]


def test_main_shows_the_bot_state_of_scenes_that_have_a_bot(run_demo):
    # Act
    _, shown = run_demo("--only", "S1,S6,F5")

    # Assert
    assert "== S1  [Checked in] The good path" in shown
    assert "== S6  [Not checked in] Redirect" in shown
    assert "== F5  Takedown" in shown


def test_main_unknown_scene_is_a_usage_error(run_demo, capsys):
    # Act / Assert
    with pytest.raises(SystemExit):
        run_demo("--only", "S9")
    assert "unknown scenes ['S9']" in capsys.readouterr().err


def test_main_pause_waits_before_each_scene(run_demo, monkeypatch):
    # Arrange
    prompts = []
    monkeypatch.setattr("builtins.input", prompts.append)

    # Act
    run_demo("--only", "F3,F1", "--pause")

    # Assert
    assert len(prompts) == 2


def test_main_stops_with_a_hint_when_the_stack_fails(run_demo, world, tmp_path):
    # Arrange
    world.crawler_fails = True

    # Act
    code, _ = run_demo("--only", "S1")

    # Assert
    assert code == 1
    assert not (tmp_path / "results.json").exists()
