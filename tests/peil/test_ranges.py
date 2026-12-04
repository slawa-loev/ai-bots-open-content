"""Tests for checking claimed bot identities against published IP ranges."""

import io
import json
from pathlib import Path

import pytest

from dabgw.peil.ranges import RANGE_URLS, Ranges, fetch, main
from dabgw.peil.report import AI_BOTS, SEARCH_BOTS


def _write(directory: Path, name: str, *prefixes: str, created: str = "2026-11-01T00:00:00"):
    entries = [{"ipv6Prefix" if ":" in p else "ipv4Prefix": p} for p in prefixes]
    (directory / f"{name}.json").write_text(
        json.dumps({"creationTime": created, "prefixes": entries})
    )


def test_verify_address_inside_published_range_returns_true(tmp_path: Path):
    # Arrange
    _write(tmp_path, "GPTBot", "192.0.2.0/24", "2001:db8::/32")
    ranges = Ranges.load(tmp_path)

    # Act
    results = [ranges.verify("GPTBot", "192.0.2.9"), ranges.verify("GPTBot", "2001:db8::1")]

    # Assert
    assert results == [True, True]


def test_verify_address_outside_published_range_returns_false(tmp_path: Path):
    # Arrange
    _write(tmp_path, "GPTBot", "192.0.2.0/24")
    ranges = Ranges.load(tmp_path)

    # Act
    result = ranges.verify("GPTBot", "198.51.100.9")

    # Assert
    assert result is False


def test_verify_bot_without_range_file_returns_none(tmp_path: Path):
    # Arrange
    _write(tmp_path, "GPTBot", "192.0.2.0/24")
    ranges = Ranges.load(tmp_path)

    # Act
    result = ranges.verify("ClaudeBot", "192.0.2.9")

    # Assert
    assert result is None


def test_verify_unparsable_address_returns_false(tmp_path: Path):
    # Arrange
    _write(tmp_path, "GPTBot", "192.0.2.0/24")
    ranges = Ranges.load(tmp_path)

    # Act
    result = ranges.verify("GPTBot", "not-an-ip")

    # Assert
    assert result is False


def test_load_records_creation_time_per_bot(tmp_path: Path):
    # Arrange
    _write(tmp_path, "bingbot", "192.0.2.0/24", created="2024-01-03T10:00:00")

    # Act
    ranges = Ranges.load(tmp_path)

    # Assert
    assert ranges.created == {"bingbot": "2024-01-03T10:00:00"}


def test_fetch_writes_one_file_per_bot(tmp_path: Path):
    # Arrange
    body = json.dumps({"creationTime": "2026-11-01", "prefixes": [{"ipv4Prefix": "192.0.2.0/24"}]})

    def opener(request, timeout):
        return io.BytesIO(body.encode())

    # Act
    fetch(tmp_path, {"GPTBot": "https://example.org/gptbot.json"}, opener=opener)

    # Assert
    assert Ranges.load(tmp_path).verify("GPTBot", "192.0.2.1") is True


def test_fetch_failing_bot_is_reported_and_others_still_written(tmp_path: Path):
    # Arrange
    body = json.dumps({"creationTime": "2026-11-01", "prefixes": [{"ipv4Prefix": "192.0.2.0/24"}]})

    def opener(request, timeout):
        if "bad" in request.full_url:
            raise OSError("connection refused")
        return io.BytesIO(body.encode())

    urls = {"GPTBot": "https://example.org/bad.json", "CCBot": "https://example.org/ok.json"}

    # Act
    failed = fetch(tmp_path, urls, opener=opener)

    # Assert
    assert failed == ["GPTBot"]
    assert sorted(p.name for p in tmp_path.iterdir()) == ["CCBot.json"]


def test_fetch_non_https_url_fails_without_opening(tmp_path: Path):
    # Arrange
    opened = []

    # Act
    failed = fetch(tmp_path, {"GPTBot": "file:///etc/passwd"}, opener=opened.append)

    # Assert
    assert (failed, opened) == (["GPTBot"], [])


def test_main_failed_download_exits_non_zero(tmp_path: Path, monkeypatch):
    # Arrange
    def refuse(request, timeout):
        raise OSError("offline")

    monkeypatch.setattr("urllib.request.urlopen", refuse)

    # Act
    with pytest.raises(SystemExit) as exit_info:
        main([str(tmp_path)])

    # Assert
    assert exit_info.value.code == 1


def test_range_urls_cover_only_bots_the_report_names():
    # Act
    unknown = set(RANGE_URLS) - set(AI_BOTS) - set(SEARCH_BOTS)

    # Assert
    assert unknown == set()
