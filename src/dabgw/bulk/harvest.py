"""Command line: harvest what the gateway's directory offers on this channel.

    python -m dabgw.bulk.harvest --directory http://gateway:8000/directory \
        --channel surf --store /srv/bulk [--only toy-repo/green-oa] \
        [--takedowns http://gateway:8000/takedowns] [--redirects /srv/redirects]

With ``--takedowns``, items the gateway's takedown feed lists are left out.
With ``--redirects``, it then writes ``<provider>/<channel>.map`` into that directory for
every provider in the store: the edge's map from an origin path to the file's
copy on the channel (``render_redirect_map``). Reload the edge to read it.

Prints one JSON line per collection: the harvest counts, ``refused`` or
``error``. Exits with 1 if any collection was refused or failed.
"""

import argparse
import json
import os
import sys
from dataclasses import asdict
from pathlib import Path

import httpx

from dabgw.bulk.application.harvesting import Harvester, HarvestError, HarvestRefused
from dabgw.bulk.application.ports import OriginError
from dabgw.bulk.connectors.http import HttpOrigin
from dabgw.bulk.domain import render_redirect_map
from dabgw.bulk.persistence.files import FileSnapshotStore
from dabgw.spec.directory import Channel, Directory, DirectoryEntry
from dabgw.spec.takedowns import TakedownFeed


def _entries(directory: Directory, harvester: Harvester, only: str | None) -> list[DirectoryEntry]:
    if only is None:
        return harvester.offered(directory)
    named = [e for e in directory.collections if f"{e.provider}/{e.collection}" == only]
    if not named:
        raise HarvestRefused(f"{only} is not in the directory")
    return named


def _taken_down(http: httpx.Client, url: str | None) -> dict[str, set[str]]:
    """The taken-down paths per provider, from the gateway's feed at ``url``."""
    paths: dict[str, set[str]] = {}
    if url is None:
        return paths
    feed = TakedownFeed.model_validate_json(http.get(url).raise_for_status().content)
    for takedown in feed.takedowns:
        paths.setdefault(takedown.provider, set()).add(takedown.path)
    return paths


def _write_redirects(store: FileSnapshotStore, channel: Channel, directory: Path) -> None:
    """Write ``<provider>/<channel>.map`` for each provider, from all its manifests.

    One folder per provider, so each edge includes only its own provider's
    map and another provider's paths can never redirect its files.
    """
    manifests = store.manifests()
    for provider in sorted({m.provider for m in manifests}):
        own = [m for m in manifests if m.provider == provider]
        folder = directory / provider
        folder.mkdir(parents=True, exist_ok=True)
        temporary = folder / f"{channel.id}.map.tmp"
        temporary.write_text(render_redirect_map(own, channel.base_url.rstrip("/")))
        os.replace(temporary, folder / f"{channel.id}.map")


def main(argv: list[str] | None = None, *, client: httpx.Client | None = None) -> int:
    """Run the harvest; return the exit code. ``client`` replaces HTTP in tests."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--directory", required=True, help="the gateway's /directory URL")
    parser.add_argument("--channel", default="surf")
    parser.add_argument("--store", required=True, type=Path)
    parser.add_argument("--only", help="provider/collection, even if not offered (to see refusals)")
    parser.add_argument("--takedowns", help="the gateway's /takedowns URL; leave those items out")
    parser.add_argument("--redirects", type=Path, help="write the edge's redirect maps here")
    args = parser.parse_args(argv)
    http = client or httpx.Client(timeout=30)
    store = FileSnapshotStore(args.store)
    harvester = Harvester(args.channel, HttpOrigin(http), store)
    directory = Directory.model_validate_json(http.get(args.directory).raise_for_status().content)
    taken_down = _taken_down(http, args.takedowns)
    try:
        entries = _entries(directory, harvester, args.only)
    except HarvestRefused as exc:
        print(json.dumps({"refused": str(exc)}))  # noqa: T201
        return 1
    code = 0
    for entry in entries:
        line: dict[str, object] = {"provider": entry.provider, "collection": entry.collection}
        try:
            line = asdict(harvester.harvest(entry, taken_down.get(entry.provider, set())))
        except HarvestRefused as exc:
            line["refused"], code = str(exc), 1
        except (HarvestError, OriginError) as exc:
            line["error"], code = str(exc), 1
        print(json.dumps(line))  # noqa: T201
    if args.redirects is not None:
        [channel] = [c for c in directory.channels if c.id == args.channel]
        _write_redirects(store, channel, args.redirects)
    return code


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
