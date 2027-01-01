import re

from tests.conftest import TEMPLATE
from tools import config
from tools.freeze import PAGES


def test_index_renders(client):
    r = client.get("/")
    assert r.status_code == 200
    assert r.mimetype == "text/html" and r.mimetype_params.get("charset", "").lower() == "utf-8"
    html = r.get_data(as_text=True)
    assert 'id="modal"' in html and "window.CAT=" in html
    assert "data:image" not in html, "base64 leaked into the rendered page"
    assert "{{" not in html and "{%" not in html
    # every pic() call produced an <img> (no key fell back to "no photo")
    pic_calls = TEMPLATE.count("{{ pic(")
    imgs = len(re.findall(r'<img class="(?:hero-pic )?rr" data-part="[^"]+" src="/static/img/render/', html))
    shortcuts = html[html.index('<nav class="pidx"'):].split("</nav>")[0].count("<img")
    assert imgs == pic_calls + shortcuts, (imgs, pic_calls, shortcuts)
    assert html.count('loading="lazy"') >= pic_calls
    # no empty alt on product images
    cards = re.sub(r'<nav class="pidx".*?</nav>', "", html, flags=re.S)  # shortcut pictures sit next to their label
    assert not re.search(r'<img class="(?:hero-pic )?rr" data-part=[^>]*alt=""', cards)
    # structure
    assert html.index("<title>") < html.index("</head>")
    assert '<meta charset="utf-8">' in html
    assert 'id="t-dark"' in html and 'aria-label="제품군"' in html


def test_head_order_boot_script_before_css(client):
    html = client.get("/").get_data(as_text=True)
    assert html.index("osteofit.theme") < html.index("catalog.css")


def test_health(client, renders):
    assert client.get("/healthz").get_json() == {"ok": True, "parts": len(renders["parts"])}


def test_the_sample_3d_page_is_gone(client):
    assert client.get("/3d").status_code == 404
    assert not (config.STATIC / "models" / "sample_star_plate.glb").exists()
    assert PAGES == {"/": "index.html"}
