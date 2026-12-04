"""Bots that name themselves as AI crawlers in their User-Agent.

A User-Agent is a claim, not an identity (demo F2): anyone can send these
names. The list matches ``$declared_bot`` in ``edge/nginx/conf.d/edge.conf``;
change both together.
"""

import re

AI_BOTS = (
    "GPTBot",
    "ClaudeBot",
    "CCBot",
    "Google-Extended",
    "PerplexityBot",
    "Bytespider",
    "ExampleAIBot",
    "meta-externalagent",
    "Amazonbot",
    "Applebot-Extended",
)

_PATTERN = re.compile("|".join(re.escape(name) for name in AI_BOTS), re.IGNORECASE)


def declared_ai_bot(user_agent: str) -> str | None:
    """Name of the AI bot a User-Agent declares, or None.

    Examples
    --------
    >>> declared_ai_bot("Mozilla/5.0 (compatible; GPTBot/1.2)")
    'GPTBot'
    >>> declared_ai_bot("Mozilla/5.0 (Macintosh)") is None
    True
    """
    match = _PATTERN.search(user_agent)
    if match is None:
        return None
    return next(name for name in AI_BOTS if name.lower() == match.group(0).lower())
