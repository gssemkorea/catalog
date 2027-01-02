"""Plates in position: one quiet skull as a map, the plates around it are the products (2027-01-01)."""
import json
import re

import pytest
from PIL import Image

from tools import config
from tools.freeze import freeze
from tools.inline import inline

STATIC = config.STATIC


@pytest.fixture(scope="module")
def html(app):
    return app.test_client().get("/").get_data(as_text=True)


@pytest.fixture(scope="module")
def cat(html):
    return json.loads(re.search(r"window\.CAT=(\{.*?\})</script>", html, re.S)[1])


def test_the_skull_is_a_map_and_not_a_row_of_products(html, renders):
    section = html.split('id="placement"')[1].split("</section>")[0]
    assert "data-set" not in section and section.count("<img") == 2
    assert "not surgical guidance" in section and "CC BY 4.0" in section
    assert [k for k in renders["sets"] if k.startswith("sk_")] == ["sk_main"]


def test_the_introduction_shows_one_anodized_skull(html, renders):
    figure = re.search(r'<figure class="f-skull.*?</figure>', html, re.S)[0]
    assert figure.count("<img") == 1 and renders["sets"]["sk_main"]["s"] in figure
    with Image.open(STATIC / renders["sets"]["sk_main"]["s"]) as im:
        px = [(r, g, b) for r, g, b, a in zip(*[iter(im.convert("RGBA").tobytes())] * 4) if a > 200]
    assert sum(b > r + 30 for r, g, b in px) > 500 and sum(r > b + 50 for r, g, b in px) > 500   # blue and gold plates


def test_one_direction_with_two_surfaces(html, cat):
    """Right and left are the same plates: one view, anodized or silver (2027-01-01)."""
    section = html.split('id="placement"')[1].split("</section>")[0]
    assert set(cat["m"]) == {"bone", "silver", "anod", "plates"}
    assert "data-side" not in section and ">Left<" not in section and ">Right<" not in section
    assert re.findall(r'data-tone="(\w+)"', section) == ["anod", "silver"]
    assert {f.name.split("-")[0] for f in (STATIC / "img" / "position").iterdir()} == {"R"}   # no picture left behind


def test_every_marked_plate_is_a_listed_product(cat):
    plates = cat["m"]["plates"]
    assert len({q["p"] for q in plates}) == 15
    for q in plates:
        x0, y0, x1, y1 = q["b"]
        assert 0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1, q
        assert x0 <= q["c"][0] <= x1 and y0 <= q["c"][1] <= y1, q
        for part in [q["p"], *([q["t"]] if "t" in q else [])]:
            assert part in cat["r"] and "c" in cat["p"][part], q


def test_a_handed_plate_names_its_other_hand(cat):
    """200-1018 sits on the side that is shown, 200-0018 is the same place on the other side."""
    assert {(q["p"], q["t"]) for q in cat["m"]["plates"] if "t" in q} == {("200-1018", "200-0018")}


def test_the_layers_cover_each_other(cat):
    m = cat["m"]
    assert len({(m[k]["w"], m[k]["h"]) for k in ("bone", "silver", "anod")}) == 1
    for k in ("bone", "silver", "anod"):
        assert (STATIC / m[k]["f"].split("/static/")[1]).exists(), m[k]["f"]


def test_a_plate_opens_the_product_window_and_the_window_shows_its_place(html):
    js = (STATIC / "js" / "catalog.js").read_text(encoding="utf-8")
    assert ".pt[data-r]" in js
    assert 'id="pm-w"' in html and "js/position.js" in html and "css/position.css" in html
    assert "plateSpot" in (STATIC / "js" / "plate.js").read_text(encoding="utf-8")


def test_exports(tmp_path):
    index, _ = freeze(tmp_path / "site")
    page = index.read_text(encoding="utf-8")
    m = json.loads(re.search(r"window\.CAT=(\{.*?\})</script>", page, re.S)[1])["m"]
    for k in ("bone", "silver", "anod"):
        assert (index.parent / m[k]["f"]).exists()
    one = tmp_path / "one.html"
    inline(index, one, 200, 60, None)
    m = json.loads(re.search(r"window\.CAT=(\{.*?\})</script>", one.read_text(encoding="utf-8"), re.S)[1])["m"]
    assert set(m) == {"bone", "anod", "plates"}                      # the single file keeps the first surface only
