from __future__ import annotations

from flask import Blueprint, abort, jsonify, redirect, render_template, request

from .assets import asset, manifest, renders

bp = Blueprint("catalog", __name__)


def cat_payload() -> dict:
    """What the page script needs: r = part -> views, s = set render -> large image."""
    r = {part: [{"l": v["l"], "c": asset(v["c"]), "f": asset(v["f"]), "w": v["w"], "h": v["h"]} for v in views]
         for part, views in renders()["parts"].items()}
    s = {key: {"f": asset(e["l"]), "w": e["w"], "h": e["h"]} for key, e in renders()["sets"].items()}
    return {"r": r, "s": s}


@bp.get("/")
def index():
    return render_template("catalog.html", cat=cat_payload())


@bp.get("/3d")
def sample3d():
    """Sample page for the interactive 3D viewer (model-viewer + Draco GLB)."""
    return render_template("sample3d.html")


@bp.get("/img/<key>")
def img(key: str):
    e = manifest().get("products", {}).get(key)
    if not e:
        abort(404)
    v = request.args.get("v", "m")
    if v not in ("t", "m", "f"):
        abort(400)
    return redirect(asset(e[v]), code=302)


@bp.get("/favicon.ico")
def favicon():
    return "", 204


@bp.get("/healthz")
def healthz():
    m = manifest()
    return jsonify(ok=True, products=len(m.get("products", {})), built=m.get("built"))
