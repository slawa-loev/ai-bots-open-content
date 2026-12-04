import subprocess
import sys
import zipfile
from pathlib import Path

from dabgw.docs.peil_kit import build

PEIL = Path(__file__).parents[2] / "src" / "dabgw" / "peil"


def test_build_peil_modules_returns_zip_importable_as_dabgw_peil(tmp_path: Path) -> None:
    # Arrange
    out = tmp_path / "site" / "peil-kit.zip"
    probe = (
        "import sys; sys.path.insert(0, sys.argv[1]);"
        "import dabgw.peil.report as r; print(r.__file__)"
    )

    # Act
    build(PEIL, out)

    # Assert
    with zipfile.ZipFile(out) as kit:
        names = set(kit.namelist())
    assert {"dabgw/__init__.py", "dabgw/peil/report.py", "dabgw/peil/ranges.py"} <= names
    assert not any("__pycache__" in name for name in names)
    imported = subprocess.run(  # noqa: S603 - fixed arguments
        [sys.executable, "-I", "-c", probe, str(out)], capture_output=True, text=True, check=True
    )
    assert imported.stdout.strip().startswith(str(out))
