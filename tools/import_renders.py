"""Copy the finished 3D renders into the catalog and write catalog/static/img/renders.json.

    python tools/import_renders.py [--src F:/workspace/catalog_시안_261229]

The renders are made outside this repository (작업자료/build_images.py, build_page.py in the
source folder). This tool only copies the webp files under a content-hashed ASCII name, so a
changed picture always gets a new URL, and drops files that are no longer listed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import config  # noqa: E402

DEFAULT_SRC = config.WORKSPACE / "catalog_시안_261229"
# The four pieces of the trocar set share one part number; file names must be ASCII (tools/freeze.py).
PIECES = {"222-1038|1캐뉼라": "222-1038|cannula", "222-1038|2드릴가이드": "222-1038|drill-guide",
          "222-1038|3트로카": "222-1038|trocar", "222-1038|4견인기": "222-1038|retractor"}

# Set renders the templates use (_sections.html, catalog.html).
SETS = ["hero", "explode", "covered", "case", "disk", "laid", "inst", "anchor", "oas",
        "sk_main", "sk_right", "sk_frost", "sk_mid", "sk_mesh",
        "withskull", "pouch", "traypouch", "fan", "shaft", "fans",
        "b_micro", "b_mid", "b_mini", "b_maxi", "b_anchor", "b_inst",
        "bg_micro", "bg_mid", "bg_mini", "bg_maxi", "bg_anchor", "bg_inst"]


def stem(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]+", "_", name)


def put(src: Path, folder: str, name: str, written: set[Path]) -> str:
    data = src.read_bytes()
    out = config.OUT / folder / f"{stem(name)}.{hashlib.sha1(data).hexdigest()[:8]}.webp"
    out.parent.mkdir(parents=True, exist_ok=True)
    if not out.exists():
        shutil.copyfile(src, out)
    written.add(out)
    return out.relative_to(config.STATIC).as_posix()


def build(src: Path) -> dict:
    data = json.loads((src / "작업자료" / "render.json").read_text(encoding="utf-8"))
    sets = [src / "static" / "img" / "set" / f"{k}-1000.webp" for k in SETS]
    absent = [v[k] for e in data.values() for v in e["v"] for k in "cf" if not (src / v[k]).exists()]
    absent += [str(f) for s in sets for f in (s, s.with_name(s.name.replace("-1000.", "-2200."))) if not f.exists()]
    if absent:
        raise SystemExit("ABORT: missing render(s):\n" + "\n".join(absent[:20]))
    written: set[Path] = set()
    parts = {}
    for part, e in data.items():
        key = PIECES.get(part, part)
        parts[key] = [{"l": v["l"], "c": put(src / v["c"], "render", f"{key}_{v['l'].lower()}-c", written), "cw": v["cw"],
                       "f": put(src / v["f"], "render", f"{key}_{v['l'].lower()}-f", written), "fw": v["fw"],
                       "w": v["w"], "h": v["h"]} for v in e["v"]]
    galleries = {}
    for small in sets:
        key = small.name[: -len("-1000.webp")]
        large = small.with_name(f"{key}-2200.webp")
        with Image.open(small) as a, Image.open(large) as b:
            galleries[key] = {"s": put(small, "set", f"{key}-s", written), "sw": a.width,
                              "l": put(large, "set", f"{key}-l", written), "lw": b.width, "w": b.width, "h": b.height}
    for folder in ("render", "set"):
        for f in (config.OUT / folder).glob("*.webp"):
            if f not in written:
                f.unlink()
    return {"parts": parts, "sets": galleries}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", type=Path, default=DEFAULT_SRC)
    data = build(ap.parse_args().src)
    config.RENDERS.write_text(json.dumps(data, ensure_ascii=False, indent=0, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(f"{config.RENDERS}  parts={len(data['parts'])}  views={sum(map(len, data['parts'].values()))}  sets={len(data['sets'])}")


if __name__ == "__main__":
    main()
