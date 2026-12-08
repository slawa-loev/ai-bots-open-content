"""Tests for the peil report on access logs."""

import gzip
import json
from pathlib import Path

import pytest

from dabgw.peil.ranges import Ranges
from dabgw.peil.report import Peil, classify, main, network, parse, read_lines, robots_from_text

_COMBINED = (
    '203.0.113.7 - - [02/Oct/2026:10:00:00 +0000] "GET /dataset.xhtml HTTP/1.1" 200 100 '
    '"-" "Mozilla/5.0 Firefox/130.0"'
)


def _line(  # noqa: PLR0913 - one parameter per log field
    ip="203.0.113.7",
    path="/dataset.xhtml",
    ua="Mozilla/5.0 Firefox/130.0",
    status=200,
    signature_agent="-",
    sender="-",
    if_none_match="-",
):
    return (
        f'{ip} - - [02/Oct/2026:10:00:00 +0000] "GET {path} HTTP/1.1" {status} 100 "-" "{ua}" '
        f'"{signature_agent}" "-" "{sender}" "text/html" "{if_none_match}" "-" 0.250'
    )


def test_parse_combined_line_returns_request_without_extras():
    # Act
    request = parse(_COMBINED)

    # Assert
    assert request is not None
    assert (request.path, request.status, request.size, request.extended) == (
        "/dataset.xhtml",
        200,
        100,
        False,
    )


def test_parse_nginx_peil_line_reads_headers_and_seconds():
    # Act
    request = parse(
        _line(signature_agent="\\x22https://bot.example\\x22", if_none_match="W/\\x22a1\\x22")
    )

    # Assert
    assert request is not None
    assert request.extended
    assert request.signature_agent == "https://bot.example"
    assert request.conditional
    assert request.ms == 250


def test_parse_apache_peil_line_reads_escaped_quotes_and_milliseconds():
    # Arrange
    line = (
        '203.0.113.7 - - [02/Oct/2026:10:00:00 +0000] "GET / HTTP/1.1" 200 - "-" '
        '"Bot \\"quoted\\"/1.0" "\\"https://bot.example\\"" "-" "ops@bot.example" "*/*" "-" "-" 42'
    )

    # Act
    request = parse(line)

    # Assert
    assert request is not None
    assert (request.user_agent, request.size, request.sender, request.ms) == (
        'Bot \\"quoted\\"/1.0',
        0,
        True,
        42,
    )
    assert request.signature_agent == "https://bot.example"


def test_parse_garbage_returns_none():
    # Act
    request = parse("not a log line")

    # Assert
    assert request is None


@pytest.mark.parametrize(
    ("user_agent", "expected"),
    [
        ("Mozilla/5.0 (compatible; GPTBot/1.2)", ("ai-training", "GPTBot")),
        ("Mozilla/5.0 (compatible; ClaudeBot/1.0)", ("ai-training", "ClaudeBot")),
        ("meta-externalagent/1.1", ("ai-training", "meta-externalagent")),
        ("Mozilla/5.0 (compatible; OAI-SearchBot/1.0)", ("ai-search", "OAI-SearchBot")),
        ("Mozilla/5.0 (compatible; PerplexityBot/1.0)", ("ai-search", "PerplexityBot")),
        ("Mozilla/5.0 AppleWebKit ChatGPT-User/1.0", ("ai-user", "ChatGPT-User")),
        ("Mozilla/5.0 (compatible; CCBot/2.0)", ("ai-unstated", "CCBot")),
        ("Mozilla/5.0 (compatible; Amazonbot/0.1)", ("ai-unstated", "Amazonbot")),
        ("Mozilla/5.0 (compatible; Bytespider)", ("ai-unstated", "Bytespider")),
        ("Mozilla/5.0 (compatible; Googlebot/2.1)", ("search", "Googlebot")),
        ("Mozilla/5.0 (compatible; SemrushBot/7~bl)", ("other-bot", "SemrushBot")),
        ("python-requests/2.32", ("other-bot", "python-requests")),
        ("-", ("other-bot", "(empty)")),
        ("Mozilla/5.0 (Macintosh) Safari/605.1.15", ("browser", "browser")),
    ],
)
def test_classify_user_agent_returns_class_and_name(user_agent, expected):
    # Act
    result = classify(user_agent)

    # Assert
    assert result == expected


def test_report_disallowed_paths_count_per_bot():
    # Arrange
    robots = robots_from_text("User-agent: Googlebot\nAllow: /\n\nUser-agent: *\nDisallow: /\n")
    peil = Peil(robots=robots)
    for line in (
        _line(path="/robots.txt", ua="GPTBot/1.2"),
        _line(path="/dataset.xhtml", ua="GPTBot/1.2"),
        _line(path="/dataset.xhtml", ua="GPTBot/1.2", status=403),
        _line(path="/dataset.xhtml", ua="Googlebot/2.1"),
    ):
        peil.add(parse(line))

    # Act
    bots = peil.report()["bots"]

    # Assert
    assert (bots["GPTBot"]["requests"], bots["GPTBot"]["disallowed"]) == (3, 2)
    assert bots["GPTBot"]["fetched_robots"]
    assert bots["Googlebot"]["disallowed"] == 0


def test_report_without_robots_leaves_disallowed_unknown():
    # Arrange
    peil = Peil()
    peil.add(parse(_line(ua="GPTBot/1.2")))

    # Act
    report = peil.report()

    # Assert
    assert report["bots"]["GPTBot"]["disallowed"] is None


def test_report_counts_signed_sender_and_conditional_requests():
    # Arrange
    peil = Peil()
    peil.add(parse(_line(ua="GPTBot/1.2", signature_agent="https://bot.example")))
    peil.add(parse(_line(ua="GPTBot/1.2", sender="ops@bot.example", if_none_match="\\x22a1\\x22")))

    # Act
    report = peil.report()

    # Assert
    gpt = report["bots"]["GPTBot"]
    assert (gpt["signed"], gpt["sender"], gpt["conditional"]) == (1, 1, 1)
    assert report["signature_agents"] == {"https://bot.example": 1}
    assert report["extended_lines"] == 2


def test_report_oai_pmh_request_counts_as_oai_kind():
    # Arrange
    peil = Peil()
    peil.add(parse(_line(path="/oai/request?verb=ListRecords&metadataPrefix=oai_dc", ua="-")))
    peil.add(parse(_line(path="/oai/request?set=verb", ua="-")))

    # Act
    report = peil.report()

    # Assert
    assert report["classes"]["other-bot"]["oai"]["requests"] == 1
    assert report["classes"]["other-bot"]["page"]["requests"] == 1


def _at(time: str, ua="Mozilla/5.0 Firefox/130.0", status=200):
    return (
        _COMBINED.replace("02/Oct/2026:10:00:00 +0000", time)
        .replace("Mozilla/5.0 Firefox/130.0", ua)
        .replace(" 200 ", f" {status} ")
    )


NONE = {
    "ai-training": 0,
    "ai-search": 0,
    "ai-user": 0,
    "ai-unstated": 0,
    "search": 0,
    "other-bot": 0,
    "browser": 0,
}


def test_report_days_count_successful_gets_per_class_by_utc_date():
    # Arrange
    peil = Peil()
    for line in (
        _at("02/Oct/2026:23:30:00 +0000"),
        _at("03/Oct/2026:01:00:00 +0200", ua="GPTBot/1.2"),  # 2 Oct 23:00 UTC
        _at("04/Oct/2026:00:00:00 +0000", ua="GPTBot/1.2"),
        _at("04/Oct/2026:00:10:00 +0000", ua="GPTBot/1.2", status=404),
    ):
        peil.add(parse(line))

    # Act
    days = peil.report()["days"]

    # Assert
    assert list(days) == ["2026-10-02", "2026-10-04"]
    assert days["2026-10-02"] == {**NONE, "ai-training": 1, "browser": 1}
    assert days["2026-10-04"] == {**NONE, "ai-training": 1}


def test_report_days_without_requests_is_empty():
    # Act
    days = Peil().report()["days"]

    # Assert
    assert days == {}


def test_report_never_contains_full_address_or_sender_value():
    # Arrange
    peil = Peil()
    peil.add(parse(_line(ip="198.51.100.23", ua="GPTBot/1.2", sender="ops@bot.example")))

    # Act
    text = json.dumps(peil.report())

    # Assert
    assert "198.51.100.23" not in text
    assert "ops@bot.example" not in text
    assert "198.51.100.0/24" in text


def test_report_with_ranges_counts_verified_and_spoofed_claims(tmp_path: Path):
    # Arrange
    (tmp_path / "GPTBot.json").write_text(
        '{"creationTime": "2026-11-01", "prefixes": [{"ipv4Prefix": "192.0.2.0/24"}]}'
    )
    peil = Peil(ranges=Ranges.load(tmp_path))
    for ip in ("192.0.2.9", "192.0.2.10", "198.51.100.23"):
        peil.add(parse(_line(ip=ip, ua="GPTBot/1.2")))
    peil.add(parse(_line(ua="ClaudeBot/1.0")))

    # Act
    report = peil.report()

    # Assert
    gpt, claude = report["bots"]["GPTBot"], report["bots"]["ClaudeBot"]
    assert (gpt["verified"], gpt["unverified"]) == (2, 1)
    assert (claude["verified"], claude["unverified"]) == (None, None)
    assert report["ranges"] == {"GPTBot": "2026-11-01"}


def test_network_ipv6_and_unparsable_return_prefix_or_unknown():
    # Act
    prefixes = [network("2001:db8:1:2::9"), network("not-an-ip")]

    # Assert
    assert prefixes == ["2001:db8:1::/48", "unknown"]


def test_main_plain_and_gz_logs_writes_json_report(tmp_path: Path, capsys):
    # Arrange
    plain = tmp_path / "access.log"
    plain.write_text(_line(ua="GPTBot/1.2") + "\nbroken\n")
    packed = tmp_path / "access.log.1.gz"
    with gzip.open(packed, "wt") as handle:
        handle.write(_COMBINED + "\n")
    robots = tmp_path / "robots.txt"
    robots.write_text("User-agent: *\nDisallow: /\n")

    # Act
    main([str(plain), str(packed), "--robots", str(robots)])

    # Assert
    report = json.loads(capsys.readouterr().out)
    assert (report["parsed_lines"], report["unparsed_lines"]) == (2, 1)
    assert report["classes"]["ai-training"]["page"]["requests"] == 1
    assert report["classes"]["browser"]["page"]["ms"] == 0
    assert report["bots"]["GPTBot"]["disallowed"] == 1
    assert report["format"] == "dabgw-peil/2"
    assert report["first"] == "2026-10-02T10:00:00+00:00"


def test_read_lines_counts_parsed_and_unparsed_lines_across_calls():
    # Arrange
    peil = Peil()

    # Act
    read_lines(peil, [_line(ua="GPTBot/1.2"), "broken"])
    read_lines(peil, [_COMBINED])

    # Assert
    report = peil.report()
    assert (report["parsed_lines"], report["unparsed_lines"]) == (2, 1)
    assert report["classes"]["ai-training"]["page"]["requests"] == 1
