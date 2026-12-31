"""First screen: the case opens by itself once (frames drawn on a canvas), with a still picture as fallback."""
import json
import re

from tools import config
from tools.freeze import freeze
from tools.inline import inline


def _hero(html):
    return re.search(r'<section class="hero">(.*?)</section>', html, re.S)[1]


def test_frames_are_listed_and_exist(client):
    data = json.loads(re.search(r'<script type="application/json" id="motion">(.*?)</script>', _hero(client.get("/").get_data(as_text=True)), re.S)[1])
    assert len(data["f"]) == len(data["h"]) == 96 and len(data["m"]) == 49
    for url in data["f"] + data["h"] + data["m"]:
        assert (config.STATIC / re.sub(r"^/static/|\?.*$", "", url)).exists(), url


def test_still_picture_stays_for_reduced_motion_and_no_script(client):
    hero = _hero(client.get("/").get_data(as_text=True))
    assert 'class="hero-set"' in hero and "prefers-reduced-motion:reduce" in hero
    css = (config.STATIC / "css" / "catalog.css").read_text(encoding="utf-8")
    assert ".mo,.mo-btn{display:none}" in css and ".hero.play .hero-set{display:none}" in css


def test_frames_are_exported_but_not_put_in_the_single_file(tmp_path):
    index, _ = freeze(tmp_path / "dist")
    for size in "fh":
        assert len(list((index.parent / "static/img/motion" / size).glob("*.webp"))) == 96
    out = tmp_path / "one.html"
    inline(index, out, 60, 30, None)
    html = out.read_text(encoding="utf-8")
    assert 'id="motion"' not in html and 'class="hero-set"' in html


def _css():
    return (config.STATIC / "css" / "catalog.css").read_text(encoding="utf-8")


def test_title_stays_and_no_other_text_replaces_it(client):
    hero = _hero(client.get("/").get_data(as_text=True))
    assert hero.index("<h1>") < hero.index('class="hero-set"') < hero.index('class="bullets"')
    assert "mo-caps" not in hero and "Everything in One Case" not in hero


def test_stage_has_a_largest_size_and_no_long_scroll():
    css = _css()
    assert not re.search(r"\.hero\.play\{[^}]*height", css)
    rule = re.search(r"\.hero-set,\.hero \.mo\{([^}]*)\}", css)[1]
    assert "1320px" in rule and "100svh" in rule


def test_visitor_can_close_and_open_the_case_again(client):
    assert re.search(r'<button type="button" class="mo-btn"', _hero(client.get("/").get_data(as_text=True)))


def test_case_video_can_be_downloaded(client):
    tag = re.search(r'<a class="mo-dl"[^>]*>', _hero(client.get("/").get_data(as_text=True)))[0]
    assert 'download="Osteo-Fit_CMF_Case.mp4"' in tag
    r = client.get(re.search(r'href="([^"]+)"', tag)[1])
    assert r.status_code == 200 and r.mimetype == "video/mp4"
    head = r.get_data()[:200_000]
    assert head[4:8] == b"ftyp" and b"moov" in head      # starts playing before all of it has arrived


def test_case_video_is_exported_but_not_offered_in_the_single_file(tmp_path):
    index, _ = freeze(tmp_path / "dist")
    assert (index.parent / re.search(r'class="mo-dl" href="([^"?]+)', index.read_text(encoding="utf-8"))[1]).exists()
    out = tmp_path / "one.html"
    inline(index, out, 60, 30, None)
    assert "mo-dl" not in re.sub(r"<style.*?</style>", "", out.read_text(encoding="utf-8"), flags=re.S)
