"""Osteo-Fit CMF catalog - Flask application factory.

    flask --app catalog run --debug
    CATALOG_ASSET_BASE=static  -> relative asset URLs (used by tools/freeze.py)
"""
from __future__ import annotations

from pathlib import Path

from flask import Flask

from . import assets, views
from .anchor import anchor_figures

PKG = Path(__file__).resolve().parent
LOGO = {"p": "img/logo/gssem-white.d52903cf.png", "w": 1190, "h": 611}


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_mapping(
        ASSET_BASE="/static",
        RENDERS_PATH=PKG / "static" / "img" / "renders.json",
        PLATES_PATH=PKG / "static" / "models" / "plates.json",
        SEND_FILE_MAX_AGE_DEFAULT=60 * 60 * 24 * 365,
        COMPRESS_MIMETYPES=["text/html", "text/css", "application/javascript", "application/json"],
        JSON_AS_ASCII=False,
    )
    app.config.from_prefixed_env("CATALOG")
    if test_config:
        app.config.update(test_config)

    app.extensions["renders"] = assets.load_renders(Path(app.config["RENDERS_PATH"]))
    app.extensions["plates"] = assets.load_renders(Path(app.config["PLATES_PATH"]))
    app.jinja_env.globals.update(asset=assets.asset, logo=LOGO, renders=assets.renders, plates=assets.plates, pack_counts=assets.pack_counts, anchor_figures=anchor_figures)
    app.jinja_env.trim_blocks = True
    app.jinja_env.lstrip_blocks = True

    try:
        from flask_compress import Compress

        Compress(app)
    except ImportError:  # optional
        pass

    if app.debug:

        @app.before_request
        def _reload_renders():
            app.extensions["renders"] = assets.load_renders(Path(app.config["RENDERS_PATH"]))

    app.register_blueprint(views.bp)
    return app
