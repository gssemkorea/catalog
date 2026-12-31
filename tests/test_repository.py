"""This repository is public: only what the pages show belongs in it, no photo sources and no internal notes."""
import re
import subprocess

import pytest
from PIL import Image

from tools import config

PICTURES = (".webp", ".png", ".jpg", ".jpeg", ".gif", ".tif", ".psd")


def _tracked():
    out = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=config.ROOT, capture_output=True)
    if out.returncode:
        pytest.skip("not a git checkout")
    return [f for f in out.stdout.decode("utf-8").split("\0") if f and (config.ROOT / f).exists()]


def test_every_picture_in_the_repository_is_on_a_page(client):
    shown = set()
    for page in ("/", "/3d"):
        shown |= set(re.findall(r"static/(img/[A-Za-z0-9_./-]+)", client.get(page).get_data(as_text=True)))
    unused = [f for f in _tracked() if f.lower().endswith(PICTURES) and f.removeprefix("catalog/static/") not in shown]
    assert not unused, (len(unused), unused[:10])


def test_no_photo_sources_old_catalogs_or_internal_notes():
    folders = ("image_assets/", "assets_src/", "ref/", "docs/ANALYSIS")
    assert not [f for f in _tracked() if f.startswith(folders)]
    words = re.compile("결정 대기|유사 모델|페이지에는? 표시하지 않|미확인|unverified")
    for f in ("README.md", "docs/DEV_NOTES.md", "tools/config.py"):
        assert not words.findall((config.ROOT / f).read_text(encoding="utf-8")), f


def test_logo_is_white_with_alpha(app):
    logo = app.jinja_env.globals["logo"]
    im = Image.open(config.STATIC / logo["p"])
    assert im.format == "PNG" and "A" in im.getbands() and im.size == (logo["w"], logo["h"])
    px = [c for c in im.convert("RGBA").get_flattened_data() if c[3] > 128]
    nonwhite = sum(1 for c in px if min(c[:3]) < 200) / len(px)
    assert nonwhite < 0.01, f"{nonwhite:.1%} non-white opaque pixels"
