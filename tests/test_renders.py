"""The page shows 3D renders for every part (applied 2026-12-29, docs/DEV_NOTES.md section 8)."""
import re

import pytest
from PIL import Image

from tests.conftest import TEMPLATE
from tools import config

SECTIONS = ["overview", "system", "placement", "sets", "micro", "mid", "mini", "maxi", "anchor", "instruments", "range", "packaging"]


@pytest.fixture(scope="module")
def html(app):
    return app.test_client().get("/").get_data(as_text=True)


def test_template_keys_resolve(renders, template_keys):
    pic_keys, data_keys = template_keys
    assert pic_keys == data_keys, "pic() calls and data-r attributes diverged"
    assert pic_keys <= set(renders["parts"])


def test_every_listed_part_has_a_render(renders):
    parts = {p.upper() for p in re.findall(r'\bdata-p="([^"]+)"', TEMPLATE)} - {"222-1038"}
    missing = sorted(p for p in parts if p not in renders["parts"])
    assert parts and not missing, missing


def test_every_item_points_at_its_own_render(renders):
    for tag in re.findall(r'<(?:div|tr) class="(?:var )?item"[^<>]*>', TEMPLATE):
        p, r = re.search(r'data-p="([^"]+)"', tag)[1].upper(), re.search(r'data-r="([^"]+)"', tag)[1]
        assert r in renders["parts"] and r.split("|")[0] == p, tag


def test_render_files_exist_and_first_view_is_the_card_picture(renders):
    for part, views in renders["parts"].items():
        assert views[0]["l"] in ("Angle", "Closed", "Front"), part
        for v in views:
            for k, w in (("c", "cw"), ("f", "fw")):
                f = config.STATIC / v[k]
                assert v[k].isascii() and f.exists(), (part, v[k])
                with Image.open(f) as im:
                    assert im.width == v[w] and "A" in im.getbands(), (part, v[k])
    for key, s in renders["sets"].items():
        assert (config.STATIC / s["s"]).exists() and (config.STATIC / s["l"]).exists(), key


def test_lidded_parts_open_on_hover_without_a_jump(renders):
    """Closed is the card picture, Open replaces it on hover: both must have the same frame."""
    for part in ("222-1216", "222-2001", "222-2010"):
        closed, opened = renders["parts"][part][:2]
        assert (closed["l"], opened["l"]) == ("Closed", "Open"), part
        assert (closed["w"], closed["h"], closed["cw"]) == (opened["w"], opened["h"], opened["cw"]), part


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


# from the product drawing, mm: width, height. GS4 is the width across the flats of its hexagon
ANCHOR_HEADS = {"GS1": ("2.48", "2.15"), "GS2": ("2.98", "2.52"), "GS3": ("2.98", "2.6"), "GS4": ("2.48", "2.3")}


def anchor_groups(html):
    sec = re.search(r'<section class="[^"]*" id="anchor".*?</section>', html, re.S)[0]
    return [g for g in sec.split('<div class="group ')[1:] if "-GS" in g]


def test_each_anchor_type_has_one_picture_with_a_drawing_for_every_model(html):
    groups = anchor_groups(html)
    assert len(groups) == 4
    for g in groups:
        assert g.count('class="zoom') == 1 and "hero-pic" not in g
        rows = re.findall(r'<tr class="item has-r"[^>]*data-r="([^"]+)"', g)
        assert rows and re.findall(r'<svg [^>]*data-dim="([^"]+)"', g) == rows
        shown = [m[1] for m in re.finditer(r'<svg ([^>]*)data-dim="([^"]+)"([^>]*)>', g) if "hidden" not in m[1] + m[3]]
        assert len(shown) == 1


def test_anchor_drawings_carry_the_catalog_values_of_their_own_model(html, renders):
    n = 0
    for g in anchor_groups(html):
        desc = dict(re.findall(r'<tr class="item has-r"[^>]*data-r="([^"]+)"[^>]*><td>([^<]+)</td>', g))
        for part, svg in re.findall(r'<svg [^>]*data-dim="([^"]+)"[^>]*>(.*?)</svg>', g, re.S):
            texts = re.findall(r"<text[^>]*>([^<]*)</text>", svg)
            *dia, length = re.findall(r"([\d.]+)mm", desc[part])
            want = {*ANCHOR_HEADS[part[4:7]], length, part,
                    f"Ø {float(dia[0])}" if len(dia) == 1 else f"a Ø {dia[0]} · b Ø {dia[1]}"}
            assert want <= set(texts), (part, want, texts)
            side = next(v for v in renders["parts"][part] if v["l"] == "Front")   # the flute shows here
            assert side["f"] in svg, part
            n += 1
    assert n == 31


def test_only_the_hexagon_of_gs4_is_measured_across_its_flats(html):
    """The front picture of GS4 shows the corners, so its width stands on a small top view instead."""
    for g in anchor_groups(html):
        for part, svg in re.findall(r'<svg [^>]*data-dim="([^"]+)"[^>]*>(.*?)</svg>', g, re.S):
            hexa = re.search(r'<path class="hx" d="M([^"]+)Z"', svg)
            assert bool(hexa) == ("GS4" in part) == ("across flats" in svg), part
            if hexa:
                pts = [tuple(map(float, p.split())) for p in hexa[1].split("L")]
                xs, ys = zip(*pts)
                assert len(pts) == 6 and (max(xs) - min(xs)) / (max(ys) - min(ys)) == pytest.approx(2 / 3 ** .5, abs=.01)


def test_system_figures_use_the_render_layout(html):
    """rf = whole object visible, caption below it (without it the render is cropped under white text)."""
    figs = re.findall(r'<figure class="([^"]*)"', html)
    assert len(figs) == 5 and all(c.split()[1:] == ["rf"] for c in figs), figs


def test_screw_pictures_carry_no_scale_bar(html):
    """A lone "2 mm" under a Ø2.0 screw reads as a dimension of the product; sizes belong in the part table."""
    css = (config.STATIC / "css" / "catalog.css").read_text(encoding="utf-8")
    js = (config.STATIC / "js" / "catalog.js").read_text(encoding="utf-8")
    assert "sbar" not in html + css + js and "scale bar" not in html and "기준)" not in html


def test_required_notices_are_on_the_page(html):
    for text in ("BodyParts3D", "CC BY 4.0", "Plate positions are not surgical guidance",
                 "Packaging design is a concept and may change", "Product images are 3D renderings"):
        assert text in html, text


def test_review_only_parts_of_the_mockup_are_not_shipped(html):
    css = (config.STATIC / "css" / "catalog.css").read_text(encoding="utf-8")
    js = (config.STATIC / "js" / "catalog.js").read_text(encoding="utf-8")
    for s in ("noindex", "시안", "rv-new", "data-old"):
        assert s not in html and s not in css and s not in js, s


def test_band_picture_is_tied_to_the_content_column():
    """On wide screens the banner picture must not stick to the window edge, away from the title."""
    css = (config.STATIC / "css" / "catalog.css").read_text(encoding="utf-8")
    assert "right:max(28px,calc((100% - 1320px)/2 + 28px))" in css and ".wrap{max-width:1320px" in css


def test_every_band_has_its_own_render_background(html, renders):
    bands = re.findall(r'<header class="band">(.*?)</header>', html, re.S)
    keys = ["bg_micro", "bg_mid", "bg_mini", "bg_maxi", "bg_anchor", "bg_inst"]
    assert len(bands) == len(keys)
    for band, key in zip(bands, keys):
        assert 'class="band-bg"' in band and renders["sets"][key]["l"] in band, key


def test_first_screen_shows_the_opened_set_and_it_is_not_repeated(html, renders):
    first = re.search(r'<section class="hero">(.*?)</section>', html, re.S)[1]
    new, old = renders["sets"]["traypouch"]["l"], renders["sets"]["hero"]["l"]
    body = html.replace(re.search(r"<script>window\.CAT=.*?</script>", html, re.S)[0], "")
    assert new in first and old not in first
    assert body.count(new) == 1 and old in body.split('id="packaging"')[1]


def _coloured(view, test):
    """Share of the visible pixels whose (r, g, b) passes the test."""
    with Image.open(config.STATIC / view["f"]) as im:
        px = [c for c in im.convert("RGBA").resize((400, max(20, 400 * im.height // im.width))).get_flattened_data() if c[3] > 200]
    return sum(test(*c[:3]) for c in px) / len(px)


@pytest.mark.parametrize("part, test", [
    ("222-0016", lambda r, g, b: r > g + 60 and r > b + 60),       # red band, as in the packed picture
    ("222-3013", lambda r, g, b: r > g + 60 and r > b + 60),
    ("222-3010", lambda r, g, b: r > b + 50 and g > b + 25)])      # yellow
def test_colour_bands_are_on_the_angle_and_the_front_picture(renders, part, test):
    for v in renders["parts"][part]:
        if v["l"] in ("Angle", "Front"):
            assert .005 < _coloured(v, test) < .08, (part, v["l"])


def test_the_packed_cutter_has_golden_grips_like_its_angle_picture(renders):
    for v in renders["parts"]["222-1030"]:
        assert _coloured(v, lambda r, g, b: r > b + 30 and g > b + 15) > .01, v["l"]
