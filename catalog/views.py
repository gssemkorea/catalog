from __future__ import annotations

from flask import Blueprint, jsonify, render_template

from .assets import asset, plates, renders, spins

bp = Blueprint("catalog", __name__)


def cat_payload() -> dict:
    """What the page script needs: r = part -> views, s = set render -> large image,
    p = product -> plate: standard colour (c), 3D file (m) and its first camera angle (a); screw: turning pictures (s),
    m = plates in position: pictures of each side and where the plates are on them, v = 3D viewer module."""
    r = {part: [{"l": v["l"], "c": asset(v["c"]), "f": asset(v["f"]), "w": v["w"], "h": v["h"]} for v in views]
         for part, views in renders()["parts"].items()}
    s = {key: {"f": asset(e["l"]), "w": e["w"], "h": e["h"]} for key, e in renders()["sets"].items()}
    p = {part: {"c": e["std"], **({"m": asset(f"models/plates/{part}.bin"), "a": e["az"]} if "az" in e else {})}
         for part, e in plates().items()}
    p |= {part: {"s": asset(f"spin/{part}.bin")} for part in spins()}
    m = {side: {k: {**e, "f": asset(e["f"])} if k != "plates" else e for k, e in d.items()} for side, d in renders()["position"].items()}
    return {"r": r, "s": s, "p": p, "m": m, "v": asset("js/viewer3d.js")}


@bp.get("/")
def index():
    return render_template("catalog.html", cat=cat_payload())


@bp.get("/favicon.ico")
def favicon():
    return "", 204


@bp.get("/healthz")
def healthz():
    return jsonify(ok=True, parts=len(renders()["parts"]))
