"""Command line: run the demo's scenes against the running stack.

    python -m dabgw.demo.run [--only S1,F1] [--pause] [--results var/demo/results.json]

It prints what each scene shows and writes every scene's numbers as JSON to
``--results``. With ``--pause`` it waits for Enter before each scene, for a
live demo. Run it from the repository root after ``just up``.

The scenes change the stack's state as a real run would: every crawl registers
a new bot, the harvest refreshes the channel's copy, F4 revokes a bot and F5
takes the last file of open-data down. S5 changes the terms and puts them
back. A run takes about a minute, most of it F4 waiting for the revocation
poll.
"""

import argparse
import json
import sys
from collections.abc import Callable
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path
from typing import TextIO

import httpx

from dabgw.demo import numbers, scenes
from dabgw.demo.scenes import Scene, SceneRun
from dabgw.demo.stack import DemoError, Runner, Stack, run_command

SCENES: dict[str, SceneRun] = {
    "S3": scenes.s3_edge_rules,
    "S6": scenes.s6_redirect,
    "S1": scenes.s1_good_path,
    "S2": scenes.s2_giveback,
    "S4": scenes.s4_not_mirrorable,
    "S5": scenes.s5_terms_change,
    "F1": scenes.f1_replay,
    "F2": scenes.f2_disguised,
    "F3": scenes.f3_spoofed_name,
    "F4": scenes.f4_revocation,
    "F5": scenes.f5_takedown,
    "N1": numbers.n1_latency,
    "N2": numbers.n2_adoption_cost,
}
"""Every scene by ID, in the order of the demo script (doc 10). N1 and N2 are its numbers."""


def show(scene: Scene, out: TextIO) -> None:
    """Print a scene: its ID, its bot's state and title, then its lines."""
    bot = f"[{scene.bot}] " if scene.bot else ""
    print(f"\n== {scene.id}  {bot}{scene.title}", file=out)
    for line in scene.lines:
        print(f"   {line}", file=out)


def run(
    stack: Stack,
    ids: list[str],
    *,
    out: TextIO,
    pause: Callable[[str], object] | None = None,
) -> list[Scene]:
    """Run the scenes named by ``ids`` in order; show each as it ends."""
    done = []
    for scene_id in ids:
        if pause is not None:
            pause(f"\nEnter: {scene_id} ")
        scene = SCENES[scene_id](stack)
        show(scene, out)
        done.append(scene)
    return done


def _ids(text: str) -> list[str]:
    ids = [part.strip().upper() for part in text.split(",") if part.strip()]
    unknown = [i for i in ids if i not in SCENES]
    if unknown:
        raise argparse.ArgumentTypeError(f"unknown scenes {unknown}; known: {list(SCENES)}")
    return ids


def main(
    argv: list[str] | None = None,
    *,
    transport: httpx.BaseTransport | None = None,
    runner: Runner = run_command,
    out: TextIO = sys.stdout,
) -> int:
    """Run the demo; return the exit code. ``transport`` and ``runner`` are for tests."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--only", type=_ids, default=list(SCENES), help="e.g. S1,F1")
    parser.add_argument("--pause", action="store_true", help="wait for Enter before each scene")
    parser.add_argument("--results", type=Path, default=Path("var/demo/results.json"))
    parser.add_argument("--root", type=Path, default=Path(), help="the repository root")
    args = parser.parse_args(argv)
    stack = Stack(root=args.root, transport=transport, run=runner)
    started = datetime.now(UTC)
    try:
        done = run(stack, args.only, out=out, pause=input if args.pause else None)
    except (DemoError, httpx.HTTPError, OSError) as exc:
        print(f"\nThe demo stopped: {exc}. Is the stack up (`just up`)?", file=out)
        return 1
    args.results.parent.mkdir(parents=True, exist_ok=True)
    results = {"started": started.isoformat(), "scenes": [asdict(s) for s in done]}
    args.results.write_text(json.dumps(results, indent=2) + "\n")
    print(f"\nNumbers written to {args.results}", file=out)
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
