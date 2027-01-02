"""Bring every finished picture into the catalog and write catalog/static/img/renders.json.

    python tools/import_renders.py            show what would change, write nothing
    python tools/import_renders.py --apply    do it

The pictures are made outside this repository. BASE holds the first complete list; every later
batch is a folder in LAYERS or SET_LAYERS, and a later folder wins over an earlier one. Never put a
new picture into the repository by hand: add its folder here, or the next import brings the old
picture back. Files are copied under a content-hashed ASCII name, so a changed picture always gets
a new URL. Everything is checked first; if a source is missing or incomplete nothing is written.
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

BASE = config.WORKSPACE / "catalog_시안_261229"
SCREWS = config.WORKSPACE / "스크류_M08_교체_261230" / "렌더"

# (folder of <part><suffix>-c.webp and -f.webp, {suffix: view name}). With several suffixes the folder
# holds whole parts: its views, in this order, replace all views of the part except Packed.
LAYERS = [
    (SCREWS / "카탈로그규격_webp", {"_side": "Front", "_angle": "Angle", "_head": "Head"}),  # 94 screws, front view first
    (BASE / "작업자료" / "좌우짝_261231" / "본렌더", {"": "Angle"}),                          # left/right pairs, same frame
    (BASE / "아노다이징_3D_261231" / "렌더" / "정면_160-405xL", {"": "Front"}),               # long square plates
    (config.WORKSPACE / "product_blueprint_J사본" / "68_전품번_1개입포장_20261231" / "카탈로그규격_webp", {"": "Packed"}),
    (BASE / "색띠_커터금색_270101" / "그림" / "사선", {"": "Angle"}),                         # coloured bands of 222-0016, 222-3010, 222-3013
    (BASE / "색띠_커터금색_270101" / "그림" / "정면", {"": "Front"}),
    (BASE / "색띠_커터금색_270101" / "그림" / "포장", {"": "Packed"}),                        # 222-1030 with golden grips
    (BASE / "보스홀_두개골_270101" / "카탈로그규격_webp_v3" / "사선", {"": "Angle"}),                 # boss plates 200-40xx, 200-41xx: scalloped slot
    (BASE / "보스홀_두개골_270101" / "카탈로그규격_webp_v3" / "정면", {"": "Front"}),
    (BASE / "보스홀_두개골_270101" / "카탈로그규격_webp_v3" / "옆", {"": "Side"}),
    (BASE / "보스홀_두개골_270101" / "포장_보스10" / "카탈로그규격_webp", {"": "Packed"}),
    (config.WORKSPACE / "catalog_포장재렌더_270102" / "그림" / "포장", {"": "Packed"}),                # 222-1030 and 222-1033 open, as their springs hold them
]
# Folders of <set>-1000.webp and <set>-2200.webp over the ones in BASE.
SET_LAYERS = [BASE / "보스홀_두개골_270101" / "소개두개골_webp",                         # skull of the introduction
              config.WORKSPACE / "catalog_배경시안_270101" / "적용_270102" / "art_webp",   # drawing behind the title of each product line
              config.WORKSPACE / "catalog_포장재렌더_270102" / "그림" / "연출",   # instruments again, 222-1030 with golden grips
              config.WORKSPACE / "catalog_포장시안_270102" / "적용" / "set_webp"]          # packaging: pk_*

# "Plates in position": the skull (bone) and, from the same camera, only its plates (silver, anod). The folder holds both sides;
# they carry the same plates, so the page shows R only. position.json lists the plates of each side in one order: p = product,
# b = box, c = a point on the plate, in parts of the picture. Where L has another product it is the other hand (t) of the one on R.
POSITION = BASE / "보스홀_두개골_270101" / "위치도_webp"

# The four pieces of the trocar set share one part number; file names must be ASCII (tools/freeze.py).
PIECES = {"222-1038|1캐뉼라": "222-1038|cannula", "222-1038|2드릴가이드": "222-1038|drill-guide",
          "222-1038|3트로카": "222-1038|trocar", "222-1038|4견인기": "222-1038|retractor"}

# Set renders the templates use (_sections.html, catalog.html).
SETS = ["explode", "covered", "case", "disk", "laid", "inst", "anchor", "oas",
        "sk_main", "traypouch", "fan", "pk_line", "pk_line2", "pk_inst", "pk_shaft", "pk_plate", "pk_screw", "pk_anchor",
        "pk_case", "pk_tools", "pk_open", "pk_shafts",
        "art_micro", "art_mid", "art_mini", "art_maxi", "art_anchor", "art_anchor2", "art_inst", "art_inst2"]


def pictures(folder: Path, problems: list[str]) -> dict[str, dict[str, Path]]:
    """{name: {ending: file}} of the <name>-<ending>.webp files in a layer folder."""
    found: dict[str, dict[str, Path]] = {}
    for f in sorted(folder.glob("*.webp")):
        name, _, ending = f.stem.rpartition("-")
        found.setdefault(name, {})[ending] = f
    if not found:
        problems.append(f"no pictures in {folder}")
    return found


def collect() -> tuple[dict, dict]:
    """Every view and set with its source files, later layers over earlier ones. Reads only."""
    problems: list[str] = []
    base = json.loads((BASE / "작업자료" / "render.json").read_text(encoding="utf-8"))
    parts = {PIECES.get(p, p): [{**v, "c": BASE / v["c"], "f": BASE / v["f"]} for v in e["v"]] for p, e in base.items()}
    by_name = {p.replace("|", "_"): p for p in parts}
    for folder, suffixes in LAYERS:
        new: dict[str, dict[str, dict]] = {}
        for name, files in pictures(folder, problems).items():
            suffix = next((s for s in suffixes if name.endswith(s)), "")
            part = by_name.get(name[: len(name) - len(suffix)])
            if part is None or suffix not in suffixes:
                problems.append(f"no such part: {folder / name}")
                continue
            new.setdefault(part, {})[suffixes[suffix]] = {k: files.get(k, folder / f"{name}-{k}.webp") for k in "cf"}
        for part, views in new.items():
            stem = part.replace("|", "_")
            ready = []
            for suffix, label in suffixes.items():
                view = views.get(label) or {k: folder / f"{stem}{suffix}-{k}.webp" for k in "cf"}
                lost = [str(f) for f in view.values() if not f.exists()]
                problems += [f"missing {f}" for f in lost]
                if not lost:
                    with Image.open(view["c"]) as c, Image.open(view["f"]) as f:
                        ready.append({"l": label, **view, "cw": c.width, "fw": f.width, "w": f.width, "h": f.height})
            old = {v["l"]: v for v in parts[part]}
            if len(suffixes) > 1:
                old = {k: v for k, v in old.items() if k == "Packed"}
                merged = {v["l"]: v for v in ready} | old
            else:
                merged = old | {v["l"]: v for v in ready}  # a replaced view keeps its place
            parts[part] = sorted(merged.values(), key=lambda v: v["l"] == "Packed")  # Packed is always the last view
    sets = {k: {e: BASE / "static" / "img" / "set" / f"{k}-{e}.webp" for e in ("1000", "2200")} for k in SETS}
    for folder in SET_LAYERS:
        for key, files in pictures(folder, problems).items():
            if key in sets:
                sets[key] = {e: folder / f"{key}-{e}.webp" for e in ("1000", "2200")}
            else:
                problems.append(f"no such set: {folder / key}")
    used = [v[k] for views in parts.values() for v in views for k in "cf"] + [f for s in sets.values() for f in s.values()]
    problems += [f"missing {f}" for f in used if not f.exists()]
    if problems:
        raise SystemExit("ABORT, nothing written:\n" + "\n".join(dict.fromkeys(problems[:20])))
    return parts, sets


def build() -> tuple[dict, dict[str, Path]]:
    """The new renders.json and {url: source file} of every picture in it."""
    copies: dict[str, Path] = {}

    def url(src: Path, folder: str, name: str) -> str:
        out = f"img/{folder}/{re.sub(r'[^A-Za-z0-9_-]+', '_', name)}.{hashlib.sha1(src.read_bytes()).hexdigest()[:8]}.webp"
        copies[out] = src
        return out

    parts, sets = collect()
    data: dict = {"parts": {}, "sets": {}, "position": {}}
    for part, views in parts.items():
        data["parts"][part] = [{"l": v["l"], "cw": v["cw"], "fw": v["fw"], "w": v["w"], "h": v["h"],
                                **{k: url(v[k], "render", f"{part}_{v['l'].lower()}-{k}") for k in "cf"}} for v in views]
    places = json.loads((POSITION / "position.json").read_text(encoding="utf-8"))
    data["position"]["plates"] = [q | ({"t": other["p"]} if other["p"] != q["p"] else {}) for q, other in zip(places["R"], places["L"], strict=True)]
    for layer in ("bone", "silver", "anod"):
        src = POSITION / f"R_{layer}.webp"
        with Image.open(src) as im:
            data["position"][layer] = {"f": url(src, "position", f"R-{layer}"), "w": im.width, "h": im.height}
    for key, files in sets.items():
        with Image.open(files["1000"]) as a, Image.open(files["2200"]) as b:
            data["sets"][key] = {"s": url(files["1000"], "set", f"{key}-s"), "sw": a.width,
                                 "l": url(files["2200"], "set", f"{key}-l"), "lw": b.width, "w": b.width, "h": b.height}
    return data, copies


def changes(old: dict, new: dict) -> list[str]:
    """One line per view or set that is new, gone, different or in another place."""
    out = []
    for part in sorted(old["parts"].keys() | new["parts"].keys()):
        a, b = ({v["l"]: (i, v) for i, v in enumerate(d["parts"].get(part, []))} for d in (old, new))
        for label in dict.fromkeys([*b, *a]):
            if a.get(label) != b.get(label):
                what = "added" if label not in a else "removed" if label not in b else "moved" if a[label][1] == b[label][1] else "replaced"
                out.append(f"{part} {label} {what}")
    out += [f"position {k}" for k in sorted(new["position"]) if old.get("position", {}).get(k) != new["position"][k]]
    return out + [f"set {k}" for k in sorted(old["sets"].keys() | new["sets"].keys()) if old["sets"].get(k) != new["sets"].get(k)]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apply", action="store_true", help="copy the pictures and write renders.json")
    args = ap.parse_args(argv)
    data, copies = build()
    old = json.loads(config.RENDERS.read_text(encoding="utf-8")) if config.RENDERS.exists() else {"parts": {}, "sets": {}}
    diff = changes(old, data)
    print(f"parts={len(data['parts'])}  views={sum(map(len, data['parts'].values()))}  sets={len(data['sets'])}")
    print(f"{len(diff)} change(s) to the published pictures:\n  " + "\n  ".join(diff) if diff else "no change to the published pictures")
    if not args.apply:
        print("nothing written (add --apply)")
        return 0
    for name, src in copies.items():
        out = config.STATIC / name
        if not out.exists():
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, out)
    config.RENDERS.write_text(json.dumps(data, ensure_ascii=False, indent=0, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    for folder in ("render", "set", "position"):
        for f in (config.OUT / folder).glob("*.webp"):
            if f.relative_to(config.STATIC).as_posix() not in copies:
                f.unlink()
    return 0


if __name__ == "__main__":
    sys.exit(main())
