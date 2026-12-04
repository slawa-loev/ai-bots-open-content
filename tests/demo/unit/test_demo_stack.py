"""Unit tests for the demo's view of the stack."""

import sys

import pytest

from dabgw.crypto.keys import public_jwk
from dabgw.demo.stack import DemoError, Ran, Stack, origin_load, run_command


def test_run_command_returns_code_and_output():
    # Act
    ran = run_command([sys.executable, "-c", "import sys; print('out'); sys.exit(3)"])

    # Assert
    assert (ran.code, ran.out) == (3, "out\n")


def test_crawl_returns_the_last_output_line_as_the_report(stack, world):
    # Act
    report = stack.crawl("open-data", "--giveback", limit=2, rule="allow")

    # Assert
    assert report["client_id"] == "bot-1"
    assert world.commands[-1][-6:] == [
        "http://origin:8080",
        "open-data",
        "--limit",
        "2",
        "--print-token",
        "--giveback",
    ]


def test_crawl_failure_raises_with_the_crawlers_error(stack, world):
    # Arrange
    world.crawler_fails = True

    # Act / Assert
    with pytest.raises(DemoError, match="the gateway is down"):
        stack.crawl("open-data")


def test_not_checked_in_starts_at_the_collection_folder_in_the_crawler_image(stack, world):
    # Act
    report = stack.not_checked_in("open-data", "GPTBot/1.2 demo-1", rule="allow")

    # Assert
    assert report["served_by"] == {"bulk:8000": 3}
    assert world.commands[-1][-3:] == [
        "http://origin:8080/files/open-data/",
        "--user-agent",
        "GPTBot/1.2 demo-1",
    ]


def test_not_checked_in_failure_raises_with_the_bots_error(tmp_path):
    # Arrange
    failing = Stack(root=tmp_path, run=lambda _: Ran(1, "", "no route\n"))

    # Act / Assert
    with pytest.raises(DemoError, match="the not_checked_in bot failed: no route"):
        failing.not_checked_in("open-data", "GPTBot/1.2", rule="allow")


def test_harvest_keeps_only_the_json_lines(stack):
    # Act
    lines = stack.harvest("--only", "toy-repo/open-data")

    # Assert
    assert lines == [
        {
            "provider": "toy-repo",
            "collection": "open-data",
            "origin_requests": 1,
            "bytes_fetched": 0,
        }
    ]


def test_origin_log_returns_entries_after_since(stack, world):
    # Arrange
    world.log.write_text('{"status": 200}\n\n{"status": 404}\n')

    # Act
    entries = stack.origin_log(stack.log_size() - 1)

    # Assert
    assert entries == [{"status": 404}]


def test_crawler_key_comes_from_var_keys(stack, world):
    # Act / Assert
    assert public_jwk(stack.crawler_key(), "") == public_jwk(world.key, "")


def test_admin_sends_the_token_from_var_keys_and_returns_the_json(stack, world):
    # Act: the fake gateway asserts the admin token
    answer = stack.admin("POST", "/admin/providers/toy-repo/takedowns", json={"path": "/f"})

    # Assert
    assert answer == {"seq": 4, "id": "td-1"}
    assert world.taken_down == ("/f", 0.0)


def test_step_runs_the_step_module_in_the_crawler_image(stack, world):
    # Act
    ran = stack.step("robots")

    # Assert
    assert ran.code == 0
    assert world.commands[-1][-6:] == [
        "--entrypoint",
        "python",
        "crawler",
        "-m",
        "dabgw.bots.step",
        "robots",
    ]


def test_step_failure_raises_unless_unchecked(stack, world):
    # Arrange
    world.failing_step = "robots"

    # Act / Assert
    with pytest.raises(DemoError, match="step robots failed: robots: the origin is down"):
        stack.step("robots")
    assert stack.step("robots", check=False).code == 1


def test_wait_returns_the_seconds_until_done(stack, world):
    # Arrange
    world.revoked_at = 1.2

    # Act
    waited = stack.wait(lambda: world.now >= world.revoked_at, timeout=5)

    # Assert: checked every half second
    assert waited == 1.5


def test_wait_gives_up_after_the_timeout(stack, world):
    # Act
    waited = stack.wait(lambda: False, timeout=2)

    # Assert
    assert waited is None
    assert world.now == 2.0


def test_origin_load_counts_only_served_files_as_files():
    # Act
    load = origin_load([{"status": 304, "uri": "/files/a.csv", "bytes": 0}])

    # Assert
    assert (load.requests, load.files, load.bytes) == (1, 0, 0)
