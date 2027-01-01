"""One window for every product: screws, anchors, instruments and kits open like the plates, without the colour choice."""
import io
import json
import re
import struct

import pytest
from PIL import Image

from tools import config
from tools.freeze import freeze
from tools.inline import inline

SPIN = config.STATIC / "spin"
PLATES = json.loads((config.STATIC / "models" / "plates.json").read_text(encoding="utf-8"))
JS = {n: (config.STATIC / "js" / f"{n}.js").read_text(encoding="utf-8") for n in ("catalog", "plate", "spin")}
KITS = {"222-0001", "222-0005", "222-1000", "222-1216", "222-1612", "222-2000", "222-2001", "222-2010"}


@pytest.fixture(scope="module")
def html(app):
    return app.test_client().get("/").get_data(as_text=True)


@pytest.fixture(scope="module")
def cat(html):
    return json.loads(re.search(r"<script>window\.CAT=(\{.*?\})</script>", html, re.S)[1])


@pytest.fixture(scope="module")
def parts(renders):
    """Screws and anchors: every part that is neither a plate nor an instrument or kit."""
    return {p for p in renders["parts"] if p not in PLATES and not p.startswith("222-")}


def test_every_screw_turns_as_blender_pictures(cat, parts):
    """The traced 3D of the plates did not match the 4K renders of the screws, so a screw turns as rendered pictures."""
    assert len(parts) == 94 and {f.stem for f in SPIN.glob("*.bin")} == parts
    assert all(re.search(rf"spin/{p}\.bin", cat["p"][p]["s"]) and "m" not in cat["p"][p] for p in parts)
    assert not (config.STATIC / "models" / "parts").exists() and not (config.STATIC / "models" / "parts.json").exists()


def frames(part):
    """[(row, column, picture bytes)] as js/spin.js reads them: count, then row, column and size of each, then the pictures."""
    b = (SPIN / f"{part}.bin").read_bytes()
    n = struct.unpack_from("<H", b)[0]
    o, out = 2 + 6 * n, []
    for i in range(n):
        row, col, size = struct.unpack_from("<BBI", b, 2 + 6 * i)
        out.append((row, col, b[o:o + size]))
        o += size
    assert o == len(b), part
    return out


def test_turning_files_are_complete(parts):
    """Three heights of 36 pictures. The angled view comes first, so the window can show it before the rest has arrived."""
    for p in parts:
        fs = frames(p)
        assert fs[0][:2] == (1, 0) and {f[0] for f in fs[:36]} == {1}, p
        assert sorted(f[:2] for f in fs) == [(r, c) for r in range(3) for c in range(36)], p
        assert len({Image.open(io.BytesIO(f[2])).size for f in fs}) == 1, p
        assert (SPIN / f"{p}.bin").stat().st_size < 4_000_000, p
    im = Image.open(io.BytesIO(frames("GS-500-2006")[0][2]))
    assert im.format == "WEBP" and im.mode == "RGBA" and im.height == 800


def test_instruments_and_kits_open_with_pictures_only(cat):
    assert not [p for p in cat["p"] if p.startswith("222-")]


def test_pictures_keep_a_margin_in_the_window():
    """A picture that fills the window looks like computer graphics; a head seen from above is the worst case."""
    css = (config.STATIC / "css" / "plate.css").read_text(encoding="utf-8")
    margin = {k: float(v) for k, v in re.findall(r"\.pm-st(\[data-v=Head\])?\{[^}]*--m:([.\d]+)", css)}
    assert margin[""] >= .13 and margin["[data-v=Head]"] >= .25          # share of the height left free above and below
    assert "dataset.v=" in JS["plate"]
    assert max(int(x) for x in re.findall(r"--h:[^;}]*?(\d+)px\)", css)) <= 440


def test_the_window_has_one_size(html):
    css = (config.STATIC / "css" / "plate.css").read_text(encoding="utf-8")
    assert "Enlarge" not in html + JS["plate"] and "pm-big" not in html and ".big" not in css


def test_only_plates_offer_colours(cat, parts):
    assert all("c" in cat["p"][p] for p in PLATES) and not any("c" in cat["p"][p] for p in parts) and not KITS & set(cat["p"])
    assert "$('c').hidden=!plate" in JS["plate"]


def test_every_product_opens_the_same_window(html):
    assert "openProduct(" in JS["catalog"] and "openPlate" not in JS["catalog"] + JS["plate"]
    assert 'id="pm-c"' in html and 'id="pm-z"' in html     # colour block and size list
    assert 'id="mv"' not in html                           # the old window only shows set pictures


def test_a_row_of_an_anchor_table_opens_the_window_too():
    assert "pickAnchor(p,true)) return" not in JS["catalog"] and "pickAnchor(p,true))return" not in JS["catalog"]
    assert "pickAnchor(p,true);" in JS["catalog"]          # the drawing on the page still follows


def test_exports(tmp_path, parts):
    index, _ = freeze(tmp_path / "dist")
    assert len(list((index.parent / "static" / "spin").glob("*.bin"))) == len(parts)
    one = tmp_path / "one.html"
    inline(index, one, 60, 30, None)
    cat = json.loads(re.search(r"<script>window\.CAT=(\{.*?\})</script>", one.read_text(encoding="utf-8"), re.S)[1])
    assert set(cat["p"]) == set(PLATES)                    # nothing turns in the single file, so nothing to say about the others
