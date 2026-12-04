"""Integration tests: the demo's scenes against the fake stack (conftest.py)."""

import pytest

from dabgw.crypto.keys import generate_key
from dabgw.demo.numbers import n1_latency, n2_adoption_cost
from dabgw.demo.scenes import (
    f1_replay,
    f2_disguised,
    f3_spoofed_name,
    f4_revocation,
    f5_takedown,
    s1_good_path,
    s2_giveback,
    s3_edge_rules,
    s4_not_mirrorable,
    s5_terms_change,
    s6_redirect,
)
from dabgw.demo.stack import DemoError
from dabgw.gateway.application.licensing import Signer

SCENES = [
    s3_edge_rules,
    s6_redirect,
    s1_good_path,
    s2_giveback,
    s4_not_mirrorable,
    s5_terms_change,
    f1_replay,
    f2_disguised,
    f3_spoofed_name,
    f4_revocation,
    f5_takedown,
    n1_latency,
    n2_adoption_cost,
]


@pytest.mark.parametrize("scene_function", SCENES, ids=lambda f: f.__name__)
def test_scene_runs_against_the_fake_stack_and_reports_lines_and_numbers(stack, scene_function):
    # Act
    scene = scene_function(stack)

    # Assert
    assert scene.lines
    assert scene.numbers


def test_s3_origin_serves_files_under_allow_but_none_under_block(stack):
    # Act
    scene = s3_edge_rules(stack)

    # Assert
    assert scene.numbers["allow"]["files"] > 0
    assert scene.numbers["block"]["files"] == 0


def test_s6_origin_serves_no_files_to_a_declared_bot_and_the_channel_serves_them_all(stack):
    # Act
    scene = s6_redirect(stack)

    # Assert
    assert scene.numbers["origin_files"] == 0
    assert scene.numbers["redirects"] == 3
    assert scene.numbers["channel_files"] == 3


def test_s6_provider_report_counts_only_this_crawls_files_for_the_declared_bot(stack, world):
    # Arrange: earlier files for the same bot and another bot already in the reports
    world.reported.update({"GPTBot": 7, "ExampleAIBot": 5})

    # Act
    scene = s6_redirect(stack)

    # Assert: the reports had caught up, so the scene did not wait
    assert scene.numbers["reported"] == 3
    assert world.now == 0


def test_f2_disguised_bot_is_served_by_the_origin_under_block(stack):
    # Act
    scene = f2_disguised(stack)

    # Assert: the fake's strict limit serves the page and one file, then 429
    assert scene.numbers["block"]["files"] == 1
    assert scene.numbers["block"]["answers"] == {200: 2, 429: 2}


def test_s1_origin_serves_fewer_files_when_the_bot_uses_the_channel(stack):
    # Act
    scene = s1_good_path(stack)

    # Assert
    assert scene.numbers["with_channel"]["files"] < scene.numbers["origin_only"]["files"]


def test_s5_without_a_refused_renewal_records_none(stack, world):
    # Arrange
    world.renewal_checks_terms = False

    # Act
    scene = s5_terms_change(stack)

    # Assert
    assert scene.numbers["renewal_refused"] is None


def test_s5_puts_the_original_terms_back_when_a_step_fails(stack, world):
    # Arrange: the metadata step fails only after the terms changed
    world.failing_step = "metadata"
    world.fails_only_after_terms_change = True

    # Act / Assert
    with pytest.raises(DemoError, match="step metadata failed"):
        s5_terms_change(stack)
    assert world.terms[-1] == b"original terms"


def test_f4_without_a_refusal_records_no_delay(stack, world):
    # Arrange
    world.revocation_lag = None

    # Act
    scene = f4_revocation(stack)

    # Assert
    assert scene.numbers["refused_after_seconds"] == {}


def test_f5_without_a_confirmation_leaves_the_item_listed(stack, world):
    # Arrange
    world.takedown_lag = None

    # Act
    scene = f5_takedown(stack)

    # Assert
    assert scene.numbers["confirmations"] == []
    assert scene.numbers["still_listed"] is True


def test_n1_stops_when_the_offline_check_refuses_the_token(stack, world):
    # Arrange: the gateway publishes a key that did not sign the token
    world.jwks = Signer(generate_key(), "other", "http://gateway:8000").jwks()

    # Act / Assert
    with pytest.raises(DemoError, match="offline check refused"):
        n1_latency(stack)


def test_n1_stops_when_introspection_does_not_permit_the_token(stack, world):
    # Arrange
    world.introspection_permits = False

    # Act / Assert
    with pytest.raises(DemoError, match="did not permit"):
        n1_latency(stack)
