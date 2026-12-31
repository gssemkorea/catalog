"""Paths used by the tools, in one place."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parent  # the render folders sit next to the catalog folder, whatever the drive

STATIC = ROOT / "catalog" / "static"
OUT = STATIC / "img"
RENDERS = OUT / "renders.json"  # written by tools/import_renders.py
DIST = ROOT / "dist"


def assert_safe_output(path: Path) -> None:
    """Refuse to write anywhere outside the catalog tree."""
    try:
        path.resolve().relative_to(ROOT)
    except ValueError as exc:  # pragma: no cover - guard
        raise SystemExit(f"refusing to write outside catalog tree: {path}") from exc
