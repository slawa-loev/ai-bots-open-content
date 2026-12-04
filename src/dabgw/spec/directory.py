"""The directory's wire format: ``GET /directory`` at the gateway.

The gateway builds it (``dabgw.gateway.domain.directory``); bulk channels and
bots read it. Access point kinds:

``origin``
    The repository itself, at the collection's path on the provider's ``origin``.
``channel``
    A bulk channel the gateway knows, found through the collection's RSL
    ``<alternate>`` URL.
``alternate``
    Any other ``<alternate>`` URL.
"""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

Name = Annotated[str, StringConstraints(pattern=r"^[a-z0-9][a-z0-9._-]*$")]
"""A provider or collection ID. Channels use it as a folder and file name, so
it never holds a ``/`` and never starts with a dot."""


class _Frozen(BaseModel):
    # Readers ignore fields they do not know, so the gateway can add some.
    model_config = ConfigDict(frozen=True, extra="ignore")


class Channel(_Frozen):
    """A bulk channel, e.g. SURF's."""

    id: str
    name: str
    operator: str
    base_url: str
    audience: str
    """The token audience the channel checks, e.g. ``urn:dabgw:network:surf``."""


class AccessPoint(_Frozen):
    """One place to fetch a collection. ``channel`` is set for kind ``channel``."""

    kind: str
    url: str
    channel: str | None = None


class GiveBack(_Frozen):
    """A give-back offer: commit to it at the gateway to give something back for the collection."""

    id: str
    kind: str
    description: str


class DirectoryEntry(_Frozen):
    """One collection in the directory. ``giveback_url`` takes commitments."""

    provider: Name
    collection: Name
    licence: str | None
    mirrorable: bool
    rsl_url: str
    licence_server: str
    metadata_url: str | None
    access: list[AccessPoint]
    giveback: list[GiveBack] = []
    giveback_url: str | None = None


class Directory(_Frozen):
    """The whole directory, as ``GET /directory`` returns it."""

    channels: list[Channel]
    collections: list[DirectoryEntry]
