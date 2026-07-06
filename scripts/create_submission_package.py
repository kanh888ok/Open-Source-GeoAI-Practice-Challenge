"""Create a zip package with GeoFlood-AI submission assets."""

from __future__ import annotations

from pathlib import Path
import zipfile
import sys


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "dist"
OUTPUT_ZIP = OUTPUT_DIR / "geoflood_ai_submission_package.zip"

INCLUDE_DIRS = [
    "assets",
    "data/fallback",
    "data/processed",
    "data/real_reference",
    "docs",
    "notebooks",
    "scripts",
    "src",
    "tests",
]
INCLUDE_FILES = [
    ".gitignore",
    "app.py",
    "LICENSE",
    "platform_check.md",
    "README.md",
    "requirements.txt",
    "requirements-notebook.txt",
    "要求.txt",
]
EXCLUDE_PARTS = {"__pycache__", ".pytest_cache", "logs", "dist", ".git"}
EXCLUDE_SUFFIXES = {".pyc", ".pyo", ".log"}


def should_include(path: Path) -> bool:
    relative = path.relative_to(ROOT)
    if any(part in EXCLUDE_PARTS for part in relative.parts):
        return False
    if path.suffix in EXCLUDE_SUFFIXES:
        return False
    return path.is_file()


def add_path(zf: zipfile.ZipFile, path: Path) -> None:
    if not should_include(path):
        return
    zf.write(path, path.relative_to(ROOT).as_posix())


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    OUTPUT_DIR.mkdir(exist_ok=True)
    if OUTPUT_ZIP.exists():
        OUTPUT_ZIP.unlink()

    with zipfile.ZipFile(OUTPUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for relative in INCLUDE_FILES:
            path = ROOT / relative
            if path.exists():
                add_path(zf, path)
        for relative in INCLUDE_DIRS:
            root = ROOT / relative
            if root.exists():
                for path in root.rglob("*"):
                    add_path(zf, path)

    print(f"Submission package written to: {OUTPUT_ZIP}")
    print(f"Size: {OUTPUT_ZIP.stat().st_size / 1024:.1f} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
