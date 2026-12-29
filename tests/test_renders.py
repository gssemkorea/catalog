"""The page shows 3D renders for every part (applied 2026-12-29, docs/DEV_NOTES.md section 8)."""
import re

import pytest
from PIL import Image

from tests.conftest import TEMPLATE
from tools import config

SECTIONS = ["system", "placement", "sets", "micro", "mid", "mini", "maxi", "anchor", "instruments", "packaging"]


@pytest.fixture(scope="module")
def html(app):
    return app.test_client().get("/").get_data(as_text=True)


def test_every_listed_part_has_a_render(renders):
    parts = {p.upper() for p in re.findall(r'\bdata-p="([^"]+)"', TEMPLATE)} - {"222-1038"}
    missing = sorted(p for p in parts if p not in renders["parts"])
    assert parts and not missing, missing


def test_every_item_points_at_its_own_render(renders):
    for tag in re.findall(r'<(?:div|tr) class="(?:var )?item"[^<>]*>', TEMPLATE):
        p, r = re.search(r'data-p="([^"]+)"', tag)[1].upper(), re.search(r'data-r="([^"]+)"', tag)[1]
        assert r in renders["parts"] and r.split("|")[0] == p, tag


def test_render_files_exist_and_first_view_is_the_angle_shot(renders):
    for part, views in renders["parts"].items():
        assert views[0]["l"] == "Angle", part
        for v in views:
            for k, w in (("c", "cw"), ("f", "fw")):
                f = config.STATIC / v[k]
                assert v[k].isascii() and f.exists(), (part, v[k])
                with Image.open(f) as im:
                    assert im.width == v[w] and "A" in im.getbands(), (part, v[k])
    for key, s in renders["sets"].items():
        assert (config.STATIC / s["s"]).exists() and (config.STATIC / s["l"]).exists(), key


def test_no_orphan_render_files(renders):
    used = {v[k] for views in renders["parts"].values() for v in views for k in "cf"}
    used |= {s[k] for s in renders["sets"].values() for k in "sl"}
    disk = {f.relative_to(config.STATIC).as_posix() for d in ("render", "set") for f in (config.OUT / d).glob("*.webp")}
    assert disk == used


def test_page_uses_no_photographs(html):
    assert not re.findall(r"static/img/(?:products|banners)/[^\"')\s]+", html)
    assert "img/images/" not in html.replace("img/images/logo", "")


def test_sections_are_in_the_approved_order(html):
    found = re.findall(r'<section class="[^"]*" id="(\w+)"', html)
    assert found == SECTIONS
    assert html.count('<nav class="pidx"') == 1
    for target in re.findall(r'href="#(\w+)"', html):
        assert f'id="{target}"' in html, target


def test_anchor_dimension_figures_keep_the_catalog_values(html):
    figs = re.findall(r'<svg [^>]*class="dimv".*?</svg>', html, re.S)
    assert len(figs) == 4
    want = [("2.4", "1.7", "Ø 1.2 / 1.6"), ("2.7", "2.52", "Ø 1.4 / 1.6 / 2.0"), ("2.7", "2.6", "Ø 1.4 / 1.6"),
            ("2.5", "2.2", "a Ø1.9·b Ø1.6 / a Ø2.2·b Ø1.8")]
    for fig, values in zip(figs, want):
        texts = re.findall(r"<text[^>]*>([^<]*)</text>", fig)
        assert set(values) <= set(texts), (values, texts)


def test_system_figures_use_the_render_layout(html):
    """rf = whole object visible, caption below it (without it the render is cropped under white text)."""
    figs = re.findall(r'<figure class="([^"]*)"', html)
    assert len(figs) == 5 and all(c.split()[1:] == ["rf"] for c in figs), figs


def test_scale_bar_text_matches_the_bar(html):
    for z in re.findall(r'<button type="button" class="zoom"(?:(?!</button>).)*class="sbar"(?:(?!</button>).)*</button>', html, re.S):
        bar = re.search(r'class="sbar"[^>]*><i>([^<]*)</i>', z)[1]
        assert re.findall(r"scale bar = (\d mm)", z) and set(re.findall(r"scale bar = (\d mm)", z)) == {bar}


def test_required_notices_are_on_the_page(html):
    for text in ("BodyParts3D", "CC BY 4.0", "Plate positions are not surgical guidance",
                 "Packaging design is a concept and may change", "Product images are 3D renderings"):
        assert text in html, text


def test_review_only_parts_of_the_mockup_are_not_shipped(html):
    css = (config.STATIC / "css" / "catalog.css").read_text(encoding="utf-8")
    js = (config.STATIC / "js" / "catalog.js").read_text(encoding="utf-8")
    for s in ("noindex", "시안", "rv-new", "data-old"):
        assert s not in html and s not in css and s not in js, s
