"""Zip the Peil modules so a browser can import them (see ``docs/peil/browser.md``).

The archive holds ``dabgw/__init__.py`` (empty) and ``dabgw/peil/*.py``. Pyodide unpacks it
into its file system and Peil runs unchanged: it uses only the standard library.
"""

import zipfile
from pathlib import Path

_EPOCH = (2020, 1, 1, 0, 0, 0)  # fixed, so the same sources give the same bytes


def build(peil_dir: Path, out: Path) -> None:
    """Write the zip of ``peil_dir``'s modules to ``out``, creating its folder."""
    out.parent.mkdir(parents=True, exist_ok=True)
    files = {"dabgw/__init__.py": b""} | {
        f"dabgw/peil/{path.name}": path.read_bytes() for path in sorted(peil_dir.glob("*.py"))
    }
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as kit:
        for name, data in files.items():
            kit.writestr(zipfile.ZipInfo(name, _EPOCH), data, zipfile.ZIP_DEFLATED)
