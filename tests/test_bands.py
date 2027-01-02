"""Title panel of a product line: it stays beside the list on wide screens, with one drawing behind the title."""
import re

import pytest
from PIL import Image

from tools import config

@pytest.fixture(scope="module")
def html(app):
    return app.test_client().get("/").get_data(as_text=True)


LINES = ["micro", "mid", "mini", "maxi", "anchor", "instruments"]
ART = {"instruments": "art_inst"}
STAGED = {"anchor": ["art_anchor", "art_anchor2"], "instruments": ["art_inst", "art_inst2"]}     # [wide, tall]


@pytest.fixture(scope="module")
def css():
    return (config.STATIC / "css" / "band.css").read_text(encoding="utf-8")


def _line(html, key):
    return re.search(rf'<section class="family ch" id="{key}".*?(?=<section class="family|</main>)', html, re.S)[0]


@pytest.mark.parametrize("key", LINES)
def test_every_line_has_its_own_drawing_and_no_old_banner(html, renders, key):
    band = re.search(r'<header class="band(?: staged)?">(.*?)</header>', _line(html, key), re.S)[1]
    art = renders["sets"][ART.get(key, f"art_{key}")]
    assert band.count("<img") == (2 if key in STAGED else 1) and 'class="%s' % ("scene" if key in STAGED else "band-art") in band and art["l"] in band
    assert "<h2>" in band and 'class="kick"' in band


@pytest.mark.parametrize("key", LINES[:4])
def test_drawing_is_see_through_so_it_works_on_light_and_dark(renders, key):
    with Image.open(config.STATIC / renders["sets"][f"art_{key}"]["l"]) as im:
        low, high = im.convert("RGBA").getchannel("A").getextrema()
        assert im.height > im.width and low == 0 and high > 200


@pytest.mark.parametrize("key", LINES[:4])
def test_a_tall_window_gets_the_large_drawing(html, key):
    """A drawing fills the height of the panel, so its width on the screen also follows the height of the window."""
    assert "max(38vw,84vh)" in re.search(r'<img class="band-art"[^>]*sizes="([^"]*)"', _line(html, key))[1]


@pytest.mark.parametrize("key", STAGED)
def test_staged_scene_has_a_wide_and_a_tall_cut(html, css, renders, key):
    """The scene is never cropped at the sides: a window that is taller than wide gets its own composition."""
    band = re.search(r'<header class="band staged">(.*?)</header>', _line(html, key), re.S)[1]
    wide, tall = (renders["sets"][k] for k in STAGED[key])
    assert band.index(wide["l"]) < band.index(tall["l"]) and 'class="scene tall"' in band
    assert .7 < wide["w"] / wide["h"] < .85 and .3 < tall["w"] / tall["h"] < .4
    assert ".scene{position:absolute;bottom:0;right:0;z-index:-1;width:100%;max-width:none;height:auto" in css


@pytest.mark.parametrize("key", [k for v in STAGED.values() for k in v])
def test_scene_is_dark_behind_the_title_and_lit_below(renders, key):
    """The title is white on the top of the picture, on the light and the dark screen alike."""
    with Image.open(config.STATIC / renders["sets"][key]["l"]) as im:
        g = im.convert("L")
        top, rest = g.crop((0, 0, g.width, int(g.height * .1))), g.crop((0, int(g.height * .3), g.width, g.height))
        assert im.width >= 1600 and top.getextrema()[1] < 40 and rest.getextrema()[1] > 200


def test_staged_panel_keeps_its_own_colours_on_the_light_screen(css):
    assert re.search(r"\.band\.staged\{[^}]*--fg:#fff", css)


def test_scene_is_smaller_in_a_low_window_so_it_does_not_reach_the_title(css):
    assert re.search(r"max-height:760px\)\{\.scene\.wide\{width:84%", css)


def test_lights_come_on_once_and_not_for_reduced_motion(css):
    script = (config.STATIC / "js" / "catalog.js").read_text(encoding="utf-8")
    assert "IntersectionObserver" in script and ".band.staged" in script
    calm = css.split("@media screen and (prefers-reduced-motion:no-preference)")
    assert len(calm) == 2 and ".staged.unlit .scene{filter:brightness(.1)" in calm[1] and "unlit" not in calm[0]


@pytest.mark.parametrize("key", STAGED["anchor"])
def test_anchor_scene_has_no_anodized_screws(renders, key):
    """Gold and green parts would be strongly warm or green; bare titanium, the grey case and the blue light are not."""
    with Image.open(config.STATIC / renders["sets"][key]["l"]) as im:
        px = list(im.convert("RGB").resize((400, 500)).get_flattened_data())
    assert sum(max(r, g) - b > 60 for r, g, b in px) < .002 * len(px)


def test_old_banner_pictures_are_gone(renders):
    assert not [k for k in renders["sets"] if re.match(r"(b|bg)_", k)]
    assert not list((config.OUT / "set").glob("b_*")) + list((config.OUT / "set").glob("bg_*"))


def test_title_stays_beside_the_list_on_wide_screens_only(css):
    wide = css[css.index("@media screen and (min-width:1100px)"):]
    assert "position:sticky" in wide and "grid-template-columns:38%" in wide
    assert "position:sticky" not in css[:css.index("@media screen and (min-width:1100px)")]


def test_group_list_stays_reachable_when_pages_are_turned(css):
    assert ".gidx{display:none" not in css


def test_a_chosen_group_is_not_hidden_behind_the_group_list():
    """The list can take more than one row, so its real height is measured."""
    rules = (config.STATIC / "css" / "chapters.css").read_text(encoding="utf-8")
    script = (config.STATIC / "js" / "chapters.js").read_text(encoding="utf-8")
    assert ".pg .group{scroll-margin-top:calc(var(--gidx,48px) + 16px)}" in rules
    assert "setProperty('--gidx'" in script


@pytest.mark.parametrize("key, part, colour", [("micro", "120-1004", "gold"), ("mid", "160-3001", "green"), ("mini", "206-1004", "silver"), ("maxi", "240-1004", "gold")])
def test_first_product_of_a_plate_line_is_large_and_in_its_standard_colour(html, key, part, colour):
    line = _line(html, key)
    leads = re.findall(r'<div class="card shape[^"]* lead".*?</button>', line, re.S)
    assert len(leads) == 1 and f'data-part="{part}"' in leads[0] and f'data-c="{colour}"' in leads[0]
    assert line.index('class="grid v-shape"') < line.index(" lead")


def test_standard_colour_is_not_replaced_by_the_shadow_of_the_light_screen(css):
    """catalog.css gives every card picture an !important shadow on the light screen; the colour rule has to win there."""
    for colour in ("gold", "green", "blue"):
        assert f":root[data-theme] .card.lead .pic img[data-c={colour}]{{filter:" in css


def test_other_lines_have_no_lead_product(html):
    assert html.count(' lead"') == 4
