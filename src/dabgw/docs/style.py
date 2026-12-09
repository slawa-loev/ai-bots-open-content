"""Check the writing-style rules of AGENTS.md in the docs.

Run as ``python -m dabgw.docs.style docs``. Errors (exit 1): em dash, ``_x_`` italics (the docs
use ``*x*``), a bold label starting a paragraph, words that are never right, contractions, avoided terms, vague negatives, and
signposting after a doc's opening paragraph. Warnings (exit 0): words wrong only in some senses,
"not X but Y", phrasal verbs, we and you, gateway terms outside gateway and Peil text, names not in
Title Case or bare direction letters, ", which" and ", and that", and sentences over 40 words.
Front matter, fenced code, inline code, URLs, link targets, HTML comments, quoted text and
hyphenated slugs (``followed-by-bots``) are skipped; ``archive/`` is skipped.
"""

import re
import sys
from collections.abc import Iterator
from pathlib import Path

SKIP = ("archive/",)
# Wrong in every sense: errors.
BANNED = r"honou?r(?:s|ed|ing)?|leverag(?:e|es|ed|ing)|tooling|ecosystems?|upstream|downstream|sits|lanes?"
# Wrong only in some senses: warnings.
CHECK_SENSE = r"names|signals?|holds|split|reach(?:es)?|surface|lands"
PHRASAL = "|".join(
    rf"(?:{verbs}) (?:{particle})"
    for verbs, particle in [
        ("deal|deals|dealt|dealing", "with"),
        ("end|ends|ended|ending", "up"),
        ("set|sets|setting", "up"),
        ("find|finds|found|finding", "out"),
        ("carry|carries|carried|carrying", "out"),
        ("point|points|pointed|pointing", "out"),
        ("turn|turns|turned|turning", "out"),
        ("go|goes|went|going", "on|through"),
        ("get|gets|got|getting", "past|around"),
        ("work|works|worked", "out"),
        ("pay|pays|paid", "off"),
        ("come|comes|came", "out of"),
        ("take|takes|took|taking", "back|on"),
        ("step|steps|stepped", "in"),
        ("let|lets", "in"),
        ("shut|shuts", "out"),
        ("stay|stays|keep|keeps|kept", "out"),
        ("look|looks|looked|looking", "at"),
        ("draw|draws|drew", "off"),
    ]
)
NAMES = (
    "machine channel|sector front door|access on conditions|federation login|vendor rules|legal rules"
    "|shared defence|selective supply|open at own cost|measure bots|register research crawlers"
    "|strengthen platforms|defend together|shape the rules|negotiate with ai operators|issue licences"
)
# A direction letter B to G standing alone: in a list or brackets, not after "direction" or "group".
BARE_LETTER = (
    r"(?<![Dd]irection )(?<![Dd]irections )(?<![Ss]cenario )(?<![Gg]roup )(?<!, )(?<!and )(?<!or )"
    r"\b[B-G]\b(?=[,)]| and | or )|(?<=[(,] )[B-G]\b(?=[,)])|(?<=\()[B-G](?=[,)])"
)
HOW_TO = ("peil/", "guides/")
GATEWAY = ("gateway/", "peil/")
# (rule, severity, pattern, flags, folders where the rule does not apply)
RULES = [
    ("em-dash", "error", "—", 0, ()),
    ("italics-marker", "error", r"(?<!\w)_(?=[^_\s])[^_]*?[^_\s]_(?!\w)", 0, ()),
    ("banned-word", "error", rf"\b(?:{BANNED})\b", re.I, ()),
    (
        "contraction",
        "error",
        r"\b\w+n't\b|\b(?:it|that|there|what|let|here)'s\b|\b\w+'(?:re|ll|ve|m)\b",
        re.I,
        (),
    ),
    ("avoided-term", "error", r"\bend states?\b|\blevers?\b|\bthe two unknowns\b", re.I, ()),
    (
        "vague-negative",
        "error",
        r"\bsays nothing about\b|\bchanges nothing\b|\bdoes nothing to\b",
        re.I,
        (),
    ),
    ("word", "warning", rf"\b(?:{CHECK_SENSE})\b", re.I, ()),
    ("not-but", "warning", r"\bnot (?!only\b)[^.;:]{1,60}? but\b|, not \w+", re.I, ()),
    ("phrasal-verb", "warning", rf"\b(?:{PHRASAL})\b", re.I, ()),
    ("we", "warning", r"\b(?:[Ww]e|[Oo]urs?|us)\b", 0, ()),
    ("you", "warning", r"\b(?:you|your|yours)\b", re.I, HOW_TO),
    ("term", "warning", r"\bedge\b(?! cases?\b)|\bcheck(?:s|ed|ing)? in\b", re.I, GATEWAY),
    ("term", "warning", r"\bbulk channels?\b", re.I, ("gateway/",)),
    ("name", "warning", rf"\b(?:{NAMES})\b", 0, ()),
    ("which", "warning", r", which\b|, and that\b", 0, ()),
]
SIGNPOST = ("signpost", "error", r"\bthis (?:section|document|doc|page|chapter)\b", re.I, ())
SENTENCE = re.compile(r"(?<=[.!?])\s+")
LONG_SENTENCE = 40
# Claim labels the research files use; the others are not allowed to start a paragraph.
CLAIM_LABELS = ("Untested", "Stated", "Shown", "No effect")

BOLD_LABEL = re.compile(r"\*\*([^*]+)[.:]\*\*\s*\S")
COMMENT = re.compile(r"<!--.*?-->", re.S)
STRIP = re.compile(
    r"`[^`]*`|, not rechecked|(?<=\|)\s*—\s*(?=\|)|\]\([^)]*\)|https?://\S+|\"[^\"]*\"|“[^”]*”|[\w]+(?:-[\w]+)+"
)


def _prose(text: str) -> Iterator[tuple[int, str]]:
    text = COMMENT.sub(lambda m: "\n" * m.group().count("\n"), text)
    lines = text.splitlines()
    n = 0
    if lines and lines[0] == "---":
        n = next((i for i, line in enumerate(lines[1:], 1) if line == "---"), -1) + 1
    fence = False
    for i in range(n, len(lines)):
        if lines[i].startswith("```"):
            fence = not fence
        elif not fence:
            yield i + 1, lines[i]


def _line_hits(rel: str, line: str, opening: bool) -> Iterator[tuple[str, str, str]]:
    """Yield (severity, rule, match) for one prose line; ``opening`` exempts it from signposting."""
    if (m := BOLD_LABEL.match(line)) and m.group(1) not in CLAIM_LABELS:
        yield "error", "bold-label", m.group().rstrip()[:-1].rstrip()
    plain = STRIP.sub(" ", line)
    table = plain.lstrip().startswith("|")
    rules = [r for r in RULES if not rel.startswith(r[4])]
    rules += [] if opening else [SIGNPOST]
    rules += [] if table else [("name", "warning", BARE_LETTER, 0, ())]
    for rule, severity, pattern, flags, _ in rules:
        for found in re.finditer(pattern, plain, flags):
            yield severity, rule, found.group()
    for sentence in [] if table else SENTENCE.split(plain):
        if (words := len(sentence.split())) > LONG_SENTENCE:
            yield "warning", "long-sentence", f"{words} words"


def _check_file(rel: str, text: str) -> list[tuple[str, str]]:
    """Return (severity, message) pairs; severity is "error" or "warning".

    The opening is the first paragraph with a line that ends in a full stop, so a metadata
    block ("Date updated: ...") before it does not count.
    """
    hits = []
    opening, seen_prose = True, False
    for n, line in _prose(text):
        if opening and (not line.strip() or line.startswith("#")):
            opening = not seen_prose
        elif opening and line.rstrip().endswith("."):
            seen_prose = True
        for severity, rule, match in _line_hits(rel, line, opening):
            hits.append((severity, f"{rel}:{n}: {severity}: {rule}: {match}"))
    return hits


def check(root: Path) -> list[str]:
    """Return one ``path:line: error|warning: rule: match`` line per hit under ``root``."""
    hits: list[str] = []
    for path in sorted(root.rglob("*.md")):
        rel = str(path.relative_to(root))
        if not rel.startswith(SKIP):
            hits += [msg for _, msg in _check_file(rel, path.read_text())]
    return hits


def main() -> None:
    """Print the hits under ``sys.argv[1]`` and a summary (or "ok"); exit 1 on errors."""
    hits = check(Path(sys.argv[1]))
    errors = sum(": error: " in h for h in hits)
    warnings = len(hits) - errors
    print("\n".join(hits))
    print(f"{errors} errors, {warnings} warnings" if hits else "ok")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
