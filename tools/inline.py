"""Turn the frozen dist/index.html into one self-contained HTML file (USB / e-mail).

    python tools/inline.py [dist/index.html] [--out dist/Osteo-Fit_CMF_Catalog.html]
                           [--width 400] [--quality 72] [--max-mb 9] [--theme dark|light]

CSS and JS are inlined and every static/ image becomes a data: URI. Each part keeps only its
angle render, embedded ONCE (not once per <img>): the tags keep only data-part and the page
script fills src from window.CAT. Parts are re-encoded to --width/--quality so the file
stays small; the zoom modal reuses the same image, without the other views.
"""
from __future__ import annotations

import argparse
import base64
import io
import json
import mimetypes
import re
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import config  # noqa: E402

mimetypes.add_type("image/webp", ".webp")


def data_uri_file(path: Path, cache: dict) -> str:
    key = str(path)
    if key not in cache:
        mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        cache[key] = f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")
    return cache[key]


def product_uri(path: Path, width: int, quality: int) -> tuple[str, int, int]:
    with Image.open(path) as im:
        im = im.convert("RGBA") if "A" in im.getbands() else im.convert("RGB")
        if max(im.size) > width:
            im.thumbnail((width, width), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, "WEBP", quality=quality, method=4)  # 6 is 100x slower with alpha, 3 % smaller
        return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii"), im.width, im.height


def inline(index: Path, out: Path, width: int, quality: int, theme: str | None) -> int:
    root = index.parent
    html = index.read_text(encoding="utf-8")
    cache: dict = {}

    # css / js / preloads
    html = re.sub(r'<link rel="stylesheet" href="(static/[^"]+)">',
                  lambda m: "<style>\n" + (root / m.group(1)).read_text(encoding="utf-8") + "\n</style>", html)
    html = re.sub(r'<script src="(static/[^"]+)" defer></script>',
                  lambda m: "<script>\n" + (root / m.group(1)).read_text(encoding="utf-8") + "\n</script>", html)
    html = re.sub(r'<link rel="preload" as="image"[^>]*>\n?', "", html)

    # tab icon: the drawing alone is enough
    html = re.sub(r'<link rel="(?:icon" type="image/png|apple-touch-icon)"[^>]*>\n?', "", html)
    html = re.sub(r'(<link rel="icon" type="image/svg\+xml"[^>]* href=")(static/[^"]+)"',
                  lambda m: m.group(1) + data_uri_file(root / m.group(2), cache) + '"', html)

    # the 3D viewer needs the internet and its own files: the plate window keeps only the colours
    html = re.sub(r'<script type="importmap">.*?</script>\n?', "", html, flags=re.S)

    # the first-screen motion is too heavy for one file: the still picture stays
    html = re.sub(r'<script type="application/json" id="motion">.*?</script>\s*<script>.*?</script>', "", html, flags=re.S)

    # part map: one re-encoded data URI per part
    cat_m = re.search(r"<script>window\.CAT=(\{.*?\})</script>", html, re.S)
    cat = json.loads(cat_m.group(1))
    for part, views in cat["r"].items():
        v = views[0]
        v["c"], v["w"], v["h"] = product_uri(root / v["f"], width, quality)
        v["f"] = None  # modal falls back to c
        cat["r"][part] = [v]
    for s in cat["s"].values():
        s["f"] = None  # modal reuses the <img> of the tile
    cat.pop("v", None)
    m = cat["m"]                            # plates in position: the one surface that is already in the page
    cat["m"] = {"plates": m["plates"], **{k: {**m[k], "f": None} for k in ("bone", "anod")}}
    cat["p"] = {part: p for part, p in cat.get("p", {}).items() if "c" in p}  # plates: the colour choice stays
    for p in cat["p"].values():
        p.pop("m", None)
        p.pop("a", None)
    cat_json = json.dumps(cat, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = html.replace(cat_m.group(0), "<script>window.CAT=" + cat_json + "</script>")

    # <img> tags
    def img_tag(m):
        tag = m.group(0)
        src = re.search(r'\ssrc="(static/[^"]+)"', tag).group(1)
        tag = re.sub(r'\s(?:srcset|sizes)="[^"]*"', "", tag)
        if " data-part=" in tag:  # part: drop src; script fills it from window.CAT
            return re.sub(r'\ssrc="static/[^"]+"', "", tag)
        return re.sub(r'\ssrc="static/[^"]+"', ' src="' + data_uri_file(root / src, cache) + '"', tag)

    html = re.sub(r'<img\b[^>]*\ssrc="static/[^"]+"[^>]*>', img_tag, html)

    html = re.sub(r'<span class="nv"[^>]*>[^<]*</span>', "", html)  # only one view per part here

    # dimension drawings: the render inside each <svg>
    html = re.sub(r'(<image (?:data-)?href=")(static/[^"]+)"',
                  lambda m: m.group(1) + product_uri(root / m.group(2), width, quality)[0] + '"', html)

    if theme:
        html = html.replace('<html lang="ko">', f'<html lang="ko" data-theme="{theme}">', 1)

    left = re.findall(r".{0,80}static/[^\"')\s]+", re.sub(r"data:[^\"')]+", "", html))
    assert not left, "static/ references remain:\n" + "\n".join(left[:10])
    out.write_text(html, encoding="utf-8", newline="\n")
    return out.stat().st_size


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("index", type=Path, nargs="?", default=config.DIST / "index.html")
    ap.add_argument("--out", type=Path, default=config.DIST / "Osteo-Fit_CMF_Catalog.html")
    ap.add_argument("--width", type=int, default=400, help="part image size limit (default 400)")
    ap.add_argument("--quality", type=int, default=72)
    ap.add_argument("--max-mb", type=float, default=9.0)
    ap.add_argument("--theme", choices=["dark", "light"], default=None,
                    help="default theme when the viewer has no stored preference")
    args = ap.parse_args()
    config.assert_safe_output(args.out)
    size = inline(args.index, args.out, args.width, args.quality, args.theme)
    mb = size / 1_048_576
    print(f"{args.out}  {mb:.2f} MB (limit {args.max_mb} MB)")
    return 0 if mb <= args.max_mb else 1


if __name__ == "__main__":
    sys.exit(main())
