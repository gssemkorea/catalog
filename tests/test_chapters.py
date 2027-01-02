"""Main page in two ways: one product line per screen turned sideways, or the earlier single long page. Every #link works in both."""
import re

from tools import config

CHAPTERS = ["Overview", "Micro Plates", "Mid Plates", "Mini Plates", "Maxi Plates", "Anchor System", "Instruments", "Sets & Packaging"]


def _html(client):
    return client.get("/").get_data(as_text=True)


def _split(html):
    main = html[html.index("<main"):html.index("</main>")]
    parts = re.split(r'(?=<section class="(?:family )?ch")', main)[1:]
    return {re.search(r'data-t="([^"]*)"', p)[1].replace("&amp;", "&"): p for p in parts}


def test_chapters_in_reading_order(client):
    assert list(_split(_html(client))) == CHAPTERS


def test_every_section_is_in_its_chapter(client):
    ch = _split(_html(client))
    for name, ids in {"Overview": ["system", "placement", "sets"], "Mid Plates": ["mid"], "Sets & Packaging": ["packaging"]}.items():
        for i in ids:
            assert f'id="{i}"' in ch[name], (name, i)
    assert 'class="hero"' in ch["Overview"] and 'class="pidx"' in ch["Overview"]


def test_every_link_of_the_page_exists(client):
    html = _html(client)
    menu = re.search(r'<nav[^>]*aria-label="제품군".*?</nav>', html, re.S)[0]
    assert [i for i in re.findall(r'class="hl" href="#(\w+)"', menu)] == ["micro", "mid", "mini", "maxi", "anchor", "instruments"]
    for target in set(re.findall(r'href="#([^"]+)"', html)):
        assert f'id="{target}"' in html, target


def test_without_script_or_on_paper_the_page_stays_one_long_page(client):
    """Paging needs html.pg, which only a script sets, and never applies to print."""
    html, css = _html(client), (config.STATIC / "css" / "chapters.css").read_text(encoding="utf-8")
    assert "classList.add('pg')" in html and '<html lang="ko">' in html
    assert "osteofit.page" in html[:html.index('class="top"')]
    rules = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    assert rules.strip().startswith(".turn,.gidx{display:none}")
    body = rules.split("}", 1)[1].strip()
    assert body.startswith("@media screen{")
    depth = 0
    for i, c in enumerate(body):
        depth += (c == "{") - (c == "}")
        if not depth and c == "}":
            assert not body[i + 1:].strip(), "rules outside @media screen"
            break


def test_page_turning_script_and_buttons_are_loaded(client):
    html = _html(client)
    assert "js/chapters.js" in html and "css/chapters.css" in html
    assert re.search(r'<div class="turn"[^>]*>.*?id="pv".*?id="nx"', html, re.S)


def test_windows_also_block_the_page_turning_bar():
    for f in ("catalog.js", "plate.js"):
        assert ".top, main, .turn, footer" in (config.STATIC / "js" / f).read_text(encoding="utf-8"), f


def test_visitor_can_choose_the_single_long_page(client):
    html = _html(client)
    assert re.search(r'aria-label="페이지 방식"[^>]*>.*?id="m-pages".*?id="m-scroll"', html, re.S)
