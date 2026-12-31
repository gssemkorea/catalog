"""Copy the packed pictures (one pouch per part, 4K) into the catalog and update renders.json.

    python tools/import_packs.py [--src <folder with <part>-f.webp and <part>-c.webp>]

Only the Packed view of the parts found in the source folder changes; it is always the last view.
Run it again after tools/import_renders.py, which rewrites the whole list.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import config  # noqa: E402
from tools.import_renders import put  # noqa: E402

DEFAULT_SRC = config.WORKSPACE / "product_blueprint_J사본" / "68_전품번_1개입포장_20261231" / "카탈로그규격_webp"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", type=Path, default=DEFAULT_SRC)
    src = ap.parse_args().src
    data = json.loads(config.RENDERS.read_text(encoding="utf-8"))
    n = 0
    for part, views in data["parts"].items():
        name = part.replace("|", "_")
        large, small = src / f"{name}-f.webp", src / f"{name}-c.webp"
        if not (large.exists() and small.exists()):
            continue
        with Image.open(large) as a, Image.open(small) as b:
            w, h, cw = a.width, a.height, b.width
        view = {"l": "Packed", "c": put(small, "render", f"{part}_packed-c", set()), "cw": cw,
                "f": put(large, "render", f"{part}_packed-f", set()), "fw": w, "w": w, "h": h}
        views[:] = [v for v in views if v["l"] != "Packed"] + [view]
        n += 1
    used = {v[k] for views in data["parts"].values() for v in views for k in "cf"}
    for f in (config.OUT / "render").glob("*_packed-*.webp"):
        if f.relative_to(config.STATIC).as_posix() not in used:
            f.unlink()
    config.RENDERS.write_text(json.dumps(data, ensure_ascii=False, indent=0, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(f"packed pictures: {n} updated")


if __name__ == "__main__":
    main()
