"""Packaging: one line of packs, its five kinds, then the packs together with the case."""
import re
from collections import Counter

from catalog import assets
from tools import config

KINDS = ["inst", "shaft", "plate", "screw", "anchor"]
JS = {n: (config.STATIC / "js" / f"{n}.js").read_text(encoding="utf-8") for n in ("pack", "catalog")}


def section(client):
    html = client.get("/").get_data(as_text=True)
    return re.search(r'<section class="sets pk" id="packaging">.*?</section>', html, re.S)[0]


def test_every_kind_has_a_button_a_place_in_the_line_and_a_picture(client, renders):
    html = section(client)
    assert re.findall(r'class="pk-hot" data-k="(\w+)"', html) == KINDS
    assert re.findall(r'<button type="button" data-k="(\w+)"', html) == KINDS
    css = (config.STATIC / "css" / "pack.css").read_text(encoding="utf-8")
    for k in KINDS:
        assert renders["sets"][f"pk_{k}"]["lw"] >= 3000 and f".pk-hot[data-k={k}]" in css


def test_named_products_are_of_that_kind_and_open_packed(client, renders):
    for k, parts in re.findall(r'data-k="(\w+)" data-line="[^"]+" data-parts="([^"]+)"', section(client)):
        for part in parts.split():
            assert assets.pack_kind(part) == k, part
            assert renders["parts"][part][-1]["l"] == "Packed", part
    assert "a.dataset.at='Packed'" in JS["pack"]
    assert ".pk-p [data-r]" in JS["catalog"] and "el.dataset.at)" in JS["catalog"]


def test_counts_are_the_packed_part_numbers(client, renders):
    packed = {p.split("|")[0] for p, views in renders["parts"].items() if views[-1]["l"] == "Packed"}
    count = Counter(map(assets.pack_kind, packed))
    assert re.findall(r"<span>(\d+) part numbers</span>", section(client)) == [str(count[k]) for k in KINDS]


def test_the_packs_are_also_shown_together_and_can_be_enlarged(client):
    html = section(client)
    assert re.findall(r'data-set="(\w+)"', html) == ["pk_case", "pk_tools", "pk_open", "fan", "pk_shafts"]
    assert "222-103" in html and "Packaging design is a concept and may change." in html
