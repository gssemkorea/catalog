"""Top bar: one row, the product lines open as a panel with pictures and groups, the reading settings sit behind one button."""
import re

import pytest

from tools import config

LINES = ["micro", "mid", "mini", "maxi", "anchor", "instruments"]


@pytest.fixture(scope="module")
def html(app):
    return app.test_client().get("/").get_data(as_text=True)


@pytest.fixture(scope="module")
def head(html):
    return html[html.index('<div class="top"'):html.index("<main")]


def _static(name):
    return (config.STATIC / name).read_text(encoding="utf-8")


def test_panel_lists_every_product_line_with_its_size(head):
    panel = head[head.index('id="menu"'):]
    assert re.findall(r'<section data-l="(\w+)"><a class="hl" href="#(\w+)">', panel) == [(i, i) for i in LINES]
    assert panel.count("Ø") == 4
    for target in ("system", "sets", "packaging"):
        assert f'href="#{target}"' in panel, target


def test_menu_numbers_come_from_the_page_itself(head):
    """Groups and their counts are read from the product lists by chapters.js, so they cannot differ from the page."""
    assert "items" in head and not re.search(r"<li>", head)
    assert "#menu [data-l=" in _static("js/chapters.js")


@pytest.mark.parametrize("button,target", [("menu-b", "menu"), ("menu-m", "menu"), ("view-b", "view")])
def test_buttons_say_what_they_open(head, button, target):
    tag = re.search(rf'<button[^>]*id="{button}"[^>]*>', head)[0]
    assert 'aria-expanded="false"' in tag and f'aria-controls="{target}"' in tag
    assert re.search(rf'id="{target}"[^>]* hidden', head)


def test_settings_are_in_one_window_and_in_english(head):
    view = head[head.index('id="view"'):head.index('id="menu-m"')]
    for i, text in {"m-pages": "Pages", "m-scroll": "Scroll", "v-shape": "By shape", "v-sku": "By part no.", "t-light": "Light", "t-dark": "Dark"}.items():
        assert re.search(rf'<button[^>]*id="{i}"[^>]*>{re.escape(text)}</button>', view), i
    assert not re.search(r">[^<]*[가-힣][^<]*<", head)


def test_light_and_dark_both_show_which_is_on():
    js = _static("js/catalog.js")
    assert "'t-light'" in js and "'t-dark'" in js


def test_search_shows_its_results_from_the_top_and_returns_afterwards():
    """On the long page the results used to appear above the window when the search began further down."""
    js = _static("js/chapters.js")
    block = js[js.index("the search list runs over all screens"):]
    assert "scrollTo({top:0" in block and "scrollTo({top:back" in block


def test_one_height_places_everything_below_the_bar():
    assert re.search(r":root\{--hh:\d+px\}", _static("css/head.css"))
    band = _static("css/band.css")
    assert "--bar:var(--hh)" in band and "calc(48px + var(--hh))" in band
    assert not re.search(r"57px|89px|105px|137px", band)


def test_old_bar_is_gone(html, head):
    assert 'class="brand"' not in head and "tbtn" not in html
    for f in ("css/catalog.css", "css/chapters.css"):
        assert not re.search(r"\.tbtn|\.brand|\.top nav|\.view\b", _static(f)), f


def test_bar_files_are_loaded(html):
    assert "css/head.css" in html and html.index("js/chapters.js") < html.index("js/head.js")
