"""Plate window: colour choice for every plate, 3D for the plates that have a model file."""
import gzip
import json
import re

import pytest

from tools import config
from tools.freeze import freeze
from tools.inline import inline

MODELS = config.STATIC / "models" / "plates"
PLATES = json.loads((config.STATIC / "models" / "plates.json").read_text(encoding="utf-8"))
JS = (config.STATIC / "js" / "plate.js").read_text(encoding="utf-8")
# shape differs from the company photo (see docs/DEV_NOTES.md): no 3D until it is settled
NO_3D = {"160-1000", "160-0000", "200-3001", "200-3004"}


@pytest.fixture(scope="module")
def html(app):
    return app.test_client().get("/").get_data(as_text=True)


@pytest.fixture(scope="module")
def cat(html):
    return json.loads(re.search(r"<script>window\.CAT=(\{.*?\})</script>", html, re.S)[1])


def test_plates_are_listed_parts_with_a_known_finish(renders):
    assert set(PLATES) <= set(renders["parts"])
    assert {e["std"] for e in PLATES.values()} == {"gold", "green", "blue", "silver", None}


def test_model_files_match_the_list(cat):
    with_model = {p for p, e in PLATES.items() if "az" in e}
    assert {f.stem for f in MODELS.glob("*.bin")} == with_model and not with_model & NO_3D
    for part, e in cat["p"].items():
        if part in PLATES:                                  # the others: tests/test_product_window.py
            assert ("m" in e) == (part in with_model) == ("a" in e), part


def test_every_thickness_of_a_mini_plate_has_a_model_except_the_estimated_lengths():
    without = {p for p, e in PLATES.items() if p.startswith("206") and "az" not in e}
    assert without == {"206-1090", "206-1091"}
    assert all("az" in PLATES[p] for p in ("120-1005", "200-0002", "200-0004", "200-2002", "200-2004"))


def test_every_boss_plate_has_a_model_with_the_rounded_slot():
    boss = [f"200-4{h}{t:02d}" for h in "01" for t in (0, 5, 10, 15, 20)]
    assert all("az" in PLATES[p] and (MODELS / f"{p}.bin").exists() for p in boss)


def test_window_names_the_standard_colour_before_it_is_chosen(html):
    assert "'Standard: '" in JS and 'id="pm-std"' in html
    assert "3D view in preparation" in JS


def test_model_files_are_complete():
    """Header (vertices, triangles) and three byte planes per number, as static/js/viewer3d.js reads them."""
    for f in MODELS.glob("*.bin"):
        b = gzip.decompress(f.read_bytes())
        nv, nt = int.from_bytes(b[:4], "little"), int.from_bytes(b[4:8], "little")
        assert nv > 100 and nt > 100 and len(b) == 8 + 3 * (nv * 3 + nv * 2 + nt * 3), f.name


def test_silver_is_the_default_and_other_colours_are_marked(html):
    assert re.findall(r"\['(\w+)','\w+','#", JS) == ["silver", "gold", "green", "blue"]
    assert "color=0;" in JS and "paint(0)} stage()" in JS
    for s in ("Standard anodized color for this part.", "Concept color. Not the standard color for this part.", "Concept color, for reference only."):
        assert s in JS, s
    for c in ("gold", "green", "blue"):
        assert f'<filter id="pm-{c}"' in html


def test_libraries_are_pinned(html):
    imports = json.loads(re.search(r'<script type="importmap">(.*?)</script>', html, re.S)[1])["imports"]
    assert all(re.search(r"@\d+\.\d+\.\d+/", u) for u in imports.values())


def test_exports(tmp_path):
    index, _ = freeze(tmp_path / "dist")
    out = index.parent / "static"
    assert len(list((out / "models" / "plates").glob("*.bin"))) == len(list(MODELS.glob("*.bin")))
    assert (out / "js" / "viewer3d.js").exists()
    one = tmp_path / "one.html"
    inline(index, one, 60, 30, None)
    html = one.read_text(encoding="utf-8")
    assert "importmap" not in html and "jsdelivr" not in html and 'id="pm-gold"' in html
    cat = json.loads(re.search(r"<script>window\.CAT=(\{.*?\})</script>", html, re.S)[1])
    assert "v" not in cat and cat["p"]["160-1026"] == {"c": "green"}


def test_front_view_of_the_long_square_plates_is_not_square(renders):
    for n in range(2, 7):
        v = next(v for v in renders["parts"][f"160-405{n}L"] if v["l"] == "Front")
        assert v["w"] / v["h"] == pytest.approx(10.7 / 8.7, abs=0.02)
