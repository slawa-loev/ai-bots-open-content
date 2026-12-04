"""Unit tests for the directory's wire format."""

import pytest
from pydantic import ValidationError

from dabgw.spec.directory import DirectoryEntry


def _entry(**overrides):
    fields = {
        "provider": "toy-repo",
        "collection": "open-data",
        "licence": "CC0-1.0",
        "mirrorable": True,
        "rsl_url": "http://gateway:8000/rsl/toy-repo.xml",
        "licence_server": "http://gateway:8000/olp/toy-repo",
        "metadata_url": None,
        "access": [],
    }
    fields.update(overrides)
    return DirectoryEntry(**fields)


def test_directory_entry_with_plain_names_is_read():
    # Act
    entry = _entry(provider="dataverse.nl", collection="dvnl_cc-by")

    # Assert
    assert (entry.provider, entry.collection) == ("dataverse.nl", "dvnl_cc-by")


@pytest.mark.parametrize("name", ["../etc", "a/b", "..", "", "Toy", "a b", "-a"])
@pytest.mark.parametrize("field", ["provider", "collection"])
def test_directory_entry_with_name_unsafe_as_path_is_refused(field, name):
    # Act / Assert: channels use these names as folder and file names
    with pytest.raises(ValidationError):
        _entry(**{field: name})
