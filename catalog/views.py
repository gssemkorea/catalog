from __future__ import annotations

from flask import Blueprint, jsonify, render_template

from .assets import asset, plates, renders

bp = Blueprint("catalog", __name__)


def cat_payload() -> dict:
    """What the page script needs: r = part -> views, s = set render -> large image,
    p = plate -> standard colour, 3D file and camera azimuth, v = 3D viewer module."""
    r = {part: [{"l": v["l"], "c": asset(v["c"]), "f": asset(v["f"]), "w": v["w"], "h": v["h"]} for v in views]
         for part, views in renders()["parts"].items()}
    s = {key: {"f": asset(e["l"]), "w": e["w"], "h": e["h"]} for key, e in renders()["sets"].items()}
    p = {part: {"c": e["std"], **({"m": asset(f"models/plates/{part}.bin"), "a": e["az"]} if "az" in e else {})}
         for part, e in plates().items()}
    return {"r": r, "s": s, "p": p, "v": asset("js/viewer3d.js")}


@bp.get("/")
def index():
    return render_template("catalog.html", cat=cat_payload())


@bp.get("/3d")
def sample3d():
    """Sample page for the interactive 3D viewer (model-viewer + Draco GLB)."""
    return render_template("sample3d.html")


@bp.get("/favicon.ico")
def favicon():
    return "", 204


@bp.get("/healthz")
def healthz():
    return jsonify(ok=True, parts=len(renders()["parts"]))
