"""Icon of the browser tab: the first two letters of the logo, readable at 16 pixels."""
import re

import pytest
from PIL import Image

from tools import config


def _links(html):
    return re.findall(r'<link rel="(icon|apple-touch-icon)"[^>]* href="/static/([^"?]+)', html)


def test_every_page_has_a_tab_icon(client):
    links = _links(client.get("/").get_data(as_text=True))
    assert [(rel, href.rsplit(".", 1)[1]) for rel, href in links] == [("icon", "png"), ("icon", "svg"), ("apple-touch-icon", "png")]
    assert all((config.STATIC / href).stat().st_size < 12_000 for _, href in links)


def test_icon_files_are_square_and_the_home_screen_one_is_opaque(client):
    (_, small), (_, svg), (_, touch) = _links(client.get("/").get_data(as_text=True))
    with Image.open(config.STATIC / small) as a, Image.open(config.STATIC / touch) as b:
        assert a.size == (48, 48) and b.size == (180, 180) and b.mode == "RGB"
    assert 'viewBox="0 0 64 64"' in (config.STATIC / svg).read_text(encoding="utf-8")


def test_single_file_carries_the_icon_itself():
    single = config.DIST / "Osteo-Fit_CMF_Catalog.html"
    if not single.exists():
        pytest.skip("single file not built")
    assert re.findall(r'<link rel="(?:icon|apple-touch-icon)"[^>]* href="([^"]{20})', single.read_text(encoding="utf-8")) == ["data:image/svg+xml;b"]
