"""Packed views: one 4K picture per part that has a 3D model, and wheel zoom in both windows."""
import json
import re

import pytest

from tools import config

PLATES = json.loads((config.STATIC / "models" / "plates.json").read_text(encoding="utf-8"))
JS = {n: (config.STATIC / "js" / f"{n}.js").read_text(encoding="utf-8") for n in ("zoom", "plate", "catalog")}
# cases, trays and screw disks are not sold in a pouch
KITS = {"222-0001", "222-0005", "222-1000", "222-1216", "222-1612", "222-2000", "222-2001", "222-2010"}
OLD = {"200-3004"}          # earlier 1600 px picture; its 3D shape is not settled (docs/DEV_NOTES.md)


def packed(renders):
    return {p: v for p, views in renders["parts"].items() for v in views if v["l"] == "Packed"}


def test_every_part_with_a_model_is_shown_packed(renders):
    no_model = {p for p, e in PLATES.items() if "az" not in e} - OLD
    assert set(packed(renders)) == set(renders["parts"]) - KITS - no_model


def test_packed_is_the_last_view_and_4k(renders):
    for part, v in packed(renders).items():
        assert renders["parts"][part][-1] is v, part
        if part not in OLD:
            # rendered on a 3840 px frame, then the empty margin is trimmed: the pouch itself is 3400 px or more
            assert max(v["w"], v["h"]) >= 3400 and v["fw"] == v["w"], part


def test_no_two_parts_share_a_packed_picture(renders):
    files = [v["f"] for v in packed(renders).values()]
    assert len(files) == len(set(files))
    small = [(config.STATIC / f).read_bytes() for f in files]
    assert len(set(small)) == len(small)


@pytest.mark.parametrize("window", ["plate", "catalog"])
def test_both_windows_zoom_the_packed_picture(window):
    assert re.search(r"v\.l===.Packed.", JS[window]) and "picZoom(" in JS[window]


def test_zoom_takes_the_wheel_pinch_and_keys(app):
    for text in ("'wheel'", "passive:false", "'pointerdown'", "'keydown'", "'dblclick'"):
        assert text in JS["zoom"], text
    html = app.test_client().get("/").get_data(as_text=True)
    assert html.index("js/zoom.") < html.index("js/catalog.")
