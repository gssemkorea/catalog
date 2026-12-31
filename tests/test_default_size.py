"""Every size table starts with (and returns to) one representative size; left and right plates have their own tables."""
import re

import pytest
from PIL import Image

from tools import config

DEFAULTS = {
    "Micro Screws": ["GS-300-1204"], "Mid Screws": ["GS-400-1606"], "Mini Screws": ["GS-500-2008"], "Maxi Screws": ["GS-600-2410"],
    "Auto Driver Self Drilling Screws": ["GS-311-1205", "GS-411-1606", "GS-511-2008"], "O.A.S IMF Screws": ["402-1708"],
    "Osteo-fit Screws (Self Drilling, Ø1.6)": ["GS-411-1606"],
    "Prebent L-Plates (Right)": ["160-0003"], "Prebent L-Plates (Left)": ["160-1003"],
    "Prebent Square Plates": ["160-4053"], "Prebent 2Hole Plates": ["160-ZY-003"], "Prebent Square 4 Hole Plates": ["160-4053L"],
    "L-Prebent Plates (Right)": ["200-0003"], "L-Prebent Plates (Left)": ["200-2003"], "Chin Prebent Plates": ["200-3005"],
    "Boss Prebent Plates (Left)": ["200-4010"], "Boss Prebent Plates (Right)": ["200-4110"],
}
PAIRS = [(f"160-100{i}", f"160-000{i}") for i in range(1, 7)] + [(f"200-200{i}", f"200-000{i}") for i in range(1, 5)]


@pytest.fixture(scope="module")
def groups(app):
    html = app.test_client().get("/").get_data(as_text=True)
    found = {}
    for g in re.split(r'(?=<div class="group )', html)[1:]:
        found.setdefault(re.search(r"<h3>(.*?)</h3>", g)[1], []).append(g)
    return found


def test_tables_open_on_the_representative_size(groups):
    for title, parts in DEFAULTS.items():
        shown = [re.search(r'class="zoom"[^>]*data-r="([^"]+)"', g)[1] for g in groups[title]]
        pictures = [re.search(r'<img class="hero-pic rr" data-part="([^"]+)"', g)[1] for g in groups[title]]
        assert shown == pictures == parts, title


def test_anchor_tables_open_on_1_6_by_8(groups):
    n = 0
    for title, gs in groups.items():
        for g in gs:
            m = re.search(r'data-dim="160-(GS\d)-08"', g)
            if not m:
                continue
            want = f"160-{m[1]}-08"
            visible = [x[2] for x in re.finditer(r'<svg ([^>]*)data-dim="([^"]+)"([^>]*)>', g) if "hidden" not in x[1] + x[3]]
            pressed = re.findall(r'<tr [^>]*data-r="([^"]+)"[^>]*aria-pressed="true"', g)
            assert visible == pressed == [want] and f'data-title="{want}"' in g, title
            n += 1
    assert n == 4


def test_no_size_table_mixes_left_and_right(groups):
    for title, gs in groups.items():
        for g in gs:
            rows = " ".join(re.findall(r'<tr class="item[^>]*><td>([^<]*)', g))
            assert not ("Left" in rows and "Right" in rows), title
    for side in ("Left", "Right"):
        g = groups[f"Prebent L-Plates ({side})"][0]
        assert g.count('<tr class="item') == 6 and 'data-n="6"' in g


def test_left_and_right_pictures_have_the_same_frame(renders):
    """Same frame + same camera distance: a pair must not look like two different sizes."""
    for left, right in PAIRS:
        a, b = renders["parts"][left][0], renders["parts"][right][0]
        assert (a["w"], a["h"], a["cw"]) == (b["w"], b["h"], b["cw"]), (left, right)
        boxes = [Image.open(config.STATIC / v["f"]).getchannel("A").point(lambda x: 255 * (x > 12)).getbbox() for v in (a, b)]
        size = [(x1 - x0, y1 - y0) for x0, y0, x1, y1 in boxes]
        assert all(abs(p - q) <= .03 * a["w"] for p, q in zip(*size)), (left, right, size)
