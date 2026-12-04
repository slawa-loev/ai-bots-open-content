"""The toy origin serves robots.txt, metadata and fixture files (M0)."""

import hashlib
import json

import pytest

from dabgw.spec.index import CollectionIndex

pytestmark = pytest.mark.e2e


def test_origin_robots_txt_points_to_rsl_licence(origin):
    # Act
    response = origin.get("/robots.txt")

    # Assert
    assert response.status_code == 200
    assert "License: http://gateway:8000/rsl/toy-repo.xml" in response.text


def test_origin_robots_txt_states_content_signals(origin):
    # Act
    lines = origin.get("/robots.txt").text.splitlines()

    # Assert: training is left out site-wide, since green-oa prohibits it
    assert "Content-Signal: search=yes, ai-input=yes" in lines
    assert "Content-Usage: /files/green-oa/ train-ai=n, ai-use=y, search=y" in lines


def test_origin_tdmrep_reserves_green_oa_only(origin):
    # Act
    response = origin.get("/.well-known/tdmrep.json")

    # Assert
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json"
    reserved = {rule["location"] for rule in json.loads(response.text) if rule["tdm-reservation"]}
    assert reserved == {"/files/green-oa/"}


def test_origin_file_matches_checksum_in_metadata_index(origin):
    # Arrange
    index = CollectionIndex.model_validate_json(origin.get("/metadata/open-data.json").content)
    item = index.items[0]

    # Act
    response = origin.get(item.path)

    # Assert
    assert response.status_code == 200
    assert hashlib.sha256(response.content).hexdigest() == item.sha256


def test_origin_collection_folder_lists_its_files_as_a_page(origin):
    # Act: where the not-checked-in bot starts (S3)
    response = origin.get("/files/open-data/")

    # Assert
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert 'href="open-data-0001.csv"' in response.text
