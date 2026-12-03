"""Build a small, deterministic installation fixture from public integration files."""

import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]


def build(output: Path) -> None:
    """Archive only installable files and public metadata; never local HA data."""
    files = [ROOT / name for name in ("hacs.json", "README.md", "LICENSE")]
    files += [
        path
        for path in (ROOT / "custom_components/plexilent").rglob("*")
        if path.is_file()
        and path.suffix in {".py", ".json", ".png"}
        and "__pycache__" not in path.parts
    ]
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        for path in sorted(files):
            info = ZipInfo(path.relative_to(ROOT).as_posix(), (2026, 12, 3, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            archive.writestr(info, path.read_bytes())


if __name__ == "__main__":
    build(Path(sys.argv[1]))
