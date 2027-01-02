"""Render list loading and the `asset()` URL helper.

`asset()` deliberately does not use `url_for('static', ...)`: the frozen export must
work over file://, so the base is a plain config string ("/static" in dev, "static"
when freezing).
"""
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from flask import current_app

_HASHED = re.compile(r"\.[0-9a-f]{8}\.(webp|png|jpg|svg)$")
_hash_cache: dict[tuple[str, int], str] = {}


def load_renders(path: Path) -> dict:
    """{"parts": {part: [view, ...]}, "sets": {key: image}} written by tools/import_renders.py."""
    return json.loads(path.read_text(encoding="utf-8"))


def renders() -> dict:
    return current_app.extensions["renders"]


def plates() -> dict:
    """{plate: {"std": standard finish or None, "az": camera azimuth of the 3D file (only when there is one)}}."""
    return current_app.extensions["plates"]


def spins() -> list[str]:
    """Screws and anchors with a file of turning pictures (static/spin/<part>.bin)."""
    return sorted(f.stem for f in (Path(current_app.static_folder) / "spin").glob("*.bin"))


def pack_kind(part: str) -> str:
    """Which kind of pack holds the part (PACKS in _sections.html)."""
    if part.startswith("222-"):
        return "inst" if part.startswith("222-103") else "shaft"
    if part.startswith(("GS-", "402-")):
        return "screw"
    return "anchor" if "-GS" in part else "plate"


def pack_counts() -> dict[str, int]:
    """{kind of pack: part numbers with a Packed view}."""
    packed = {part.split("|")[0] for part, views in renders()["parts"].items() if any(v["l"] == "Packed" for v in views)}
    return Counter(pack_kind(part) for part in packed)


def view(part: str, label: str) -> dict:
    return next(v for v in renders()["parts"][part] if v["l"] == label)


def static_hash(rel: str) -> str:
    """Short content hash of a file under the static folder (for ?v= busting)."""
    p = Path(current_app.static_folder) / rel
    try:
        key = (rel, p.stat().st_mtime_ns)
    except FileNotFoundError:
        return "0"
    if key not in _hash_cache:
        _hash_cache[key] = hashlib.sha1(p.read_bytes()).hexdigest()[:8]
    return _hash_cache[key]


def asset(rel: str, versioned: bool = True) -> str:
    base = current_app.config["ASSET_BASE"].rstrip("/")
    rel = rel.lstrip("/")
    if versioned and not _HASHED.search(rel):
        rel = f"{rel}?v={static_hash(rel)}"
    return f"{base}/{rel}"
