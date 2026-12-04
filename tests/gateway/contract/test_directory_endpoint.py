"""Contract tests for ``GET /directory``."""


def test_directory_lists_collections_and_channels(client):
    # Act
    response = client.get("/directory")

    # Assert
    assert response.status_code == 200
    body = response.json()
    assert [c["id"] for c in body["channels"]] == ["surf"]
    collections = {c["collection"]: c for c in body["collections"]}
    assert [a["kind"] for a in collections["open-data"]["access"]] == ["origin", "channel"]
    assert [a["kind"] for a in collections["green-oa"]["access"]] == ["origin"]


def test_directory_without_channels_file_lists_no_channels(client_without_channels):
    # Act
    body = client_without_channels.get("/directory").json()

    # Assert
    assert body["channels"] == []
