"""Build the channel directory: where each collection can be fetched.

The edge points refused bots here (``Link: <.../directory>; rel="alternate"``).
The wire format is in ``dabgw.spec.directory``. Besides each collection's access
points, the directory lists the known channels.
"""

from pathlib import Path

import yaml

from dabgw.spec.directory import (
    AccessPoint,
    Channel,
    Directory,
    DirectoryEntry,
    GiveBack,
)
from dabgw.terms.models import ProviderTerms


def load_channels(path: Path) -> list[Channel]:
    """Load the channel list from a YAML file."""
    return [Channel.model_validate(item) for item in yaml.safe_load(path.read_text())]


def _channel_for(url: str, channels: list[Channel]) -> Channel | None:
    for channel in channels:
        if url.startswith(channel.base_url.rstrip("/") + "/"):
            return channel
    return None


def build_directory(
    providers: list[ProviderTerms], channels: list[Channel], *, gateway_url: str
) -> Directory:
    """Build the directory from the providers' terms and the known channels.

    Assumption: the origin serves a collection's metadata index at
    ``/metadata/<collection>.json``, as the toy origin does.
    """
    entries = []
    gateway_url = gateway_url.rstrip("/")
    for terms in providers:
        origin = terms.origin.rstrip("/") if terms.origin else None
        for collection in terms.collections:
            access = []
            if origin is not None:
                access.append(AccessPoint(kind="origin", url=origin + collection.url))
            for alternate in collection.alternates:
                channel = _channel_for(alternate.url, channels)
                kind, channel_id = ("channel", channel.id) if channel else ("alternate", None)
                access.append(AccessPoint(kind=kind, url=alternate.url, channel=channel_id))
            entries.append(
                DirectoryEntry(
                    provider=terms.provider,
                    collection=collection.id,
                    licence=collection.licence,
                    mirrorable=collection.mirrorable,
                    rsl_url=f"{gateway_url}/rsl/{terms.provider}.xml",
                    licence_server=terms.server,
                    metadata_url=f"{origin}/metadata/{collection.id}.json" if origin else None,
                    access=access,
                    giveback=[GiveBack(**offer.model_dump()) for offer in collection.giveback],
                    giveback_url=(
                        f"{gateway_url}/giveback/{terms.provider}/commitments"
                        if collection.giveback
                        else None
                    ),
                )
            )
    return Directory(channels=channels, collections=entries)


def channel_serves(directory: Directory, channel: str, provider: str, collection: str) -> bool:
    """True if the directory lists ``channel`` as an access point for the collection."""
    return any(
        entry.provider == provider
        and entry.collection == collection
        and any(a.kind == "channel" and a.channel == channel for a in entry.access)
        for entry in directory.collections
    )
