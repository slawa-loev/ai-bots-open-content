"""Shared by the harvest and the origin fixtures, which both write nginx map files."""


def nginx_quoted(text: str) -> str | None:
    """``text`` as an nginx quoted string, or None if nginx would read it differently.

    nginx reads ``$`` in a map value as a variable and has no escape for it, so
    such text is refused. Control characters would break the line.

    Examples
    --------
    >>> nginx_quoted("/files/a.csv")
    '"/files/a.csv"'
    >>> nginx_quoted("/files/$a") is None
    True
    """
    if "$" in text or any(ord(char) < 32 or ord(char) == 127 for char in text):  # noqa: PLR2004
        return None
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'
