"""Importing the pictures again must give the published catalog, never an earlier picture."""
import json

import pytest
from PIL import Image

from tools import config, import_renders as ir


def _pic(path, shade, size=(40, 80)):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGBA", size, (shade, shade, shade, 255)).save(path, "WEBP", lossless=True)


def _pair(folder, name, shade):
    _pic(folder / f"{name}-c.webp", shade, (20, 40))
    _pic(folder / f"{name}-f.webp", shade)


@pytest.fixture
def tree(tmp_path, monkeypatch):
    """A small workspace: one screw and one plate in the base list, and one folder per later layer."""
    base = tmp_path / "base"
    parts = {}
    for part, labels in (("GS-1", ["Angle", "Side", "Head"]), ("160-1", ["Angle", "Front", "Packed"])):
        views = []
        for label in labels:
            _pair(base / "r", f"{part}_{label}", 10)
            views.append({"l": label, "c": f"r/{part}_{label}-c.webp", "cw": 20, "f": f"r/{part}_{label}-f.webp", "fw": 40, "w": 40, "h": 80})
        parts[part] = {"v": views}
    (base / "작업자료").mkdir()
    (base / "작업자료" / "render.json").write_text(json.dumps(parts), encoding="utf-8")
    for key in ("hero", "b_mid"):
        _pic(base / "static" / "img" / "set" / f"{key}-1000.webp", 10, (20, 10))
        _pic(base / "static" / "img" / "set" / f"{key}-2200.webp", 10, (40, 20))
    for name in ("side", "angle", "head"):
        _pair(tmp_path / "screws", f"GS-1_{name}", 200)
    _pair(tmp_path / "pairs", "160-1", 150)
    for part in ("GS-1", "160-1"):
        _pair(tmp_path / "packs", part, 100 + len(part))
    _pic(tmp_path / "banners" / "b_mid-1000.webp", 220, (20, 10))
    _pic(tmp_path / "banners" / "b_mid-2200.webp", 220, (40, 20))

    static = tmp_path / "static"
    monkeypatch.setattr(config, "STATIC", static)
    monkeypatch.setattr(config, "OUT", static / "img")
    monkeypatch.setattr(config, "RENDERS", static / "img" / "renders.json")
    monkeypatch.setattr(ir, "BASE", base)
    monkeypatch.setattr(ir, "SETS", ["hero", "b_mid"])
    monkeypatch.setattr(ir, "LAYERS", [
        (tmp_path / "screws", {"_side": "Front", "_angle": "Angle", "_head": "Head"}),
        (tmp_path / "pairs", {"": "Angle"}),
        (tmp_path / "packs", {"": "Packed"}),
    ])
    monkeypatch.setattr(ir, "SET_LAYERS", [tmp_path / "banners"])
    for side in "RL":
        for layer in ("bone", "silver", "anod"):
            _pic(tmp_path / "position" / f"{side}_{layer}.webp", 90, (30, 40))
    (tmp_path / "position" / "position.json").write_text(json.dumps({s: [{"p": "160-1", "b": [0, 0, 1, 1], "c": [.5, .5]}] for s in "RL"}), encoding="utf-8")
    monkeypatch.setattr(ir, "POSITION", tmp_path / "position")
    (static / "img").mkdir(parents=True)
    return tmp_path


def _published():
    return json.loads(config.RENDERS.read_text(encoding="utf-8"))


def _shade(url):
    with Image.open(config.STATIC / url) as im:
        return im.convert("RGBA").getpixel((0, 0))[0]


def _files():
    return {f.relative_to(config.STATIC).as_posix(): f.read_bytes() for f in config.OUT.rglob("*") if f.is_file()}


def test_one_run_puts_every_later_picture_over_the_base(tree):
    assert ir.main(["--apply"]) == 0
    data = _published()
    screw, plate = data["parts"]["GS-1"], data["parts"]["160-1"]
    assert [(v["l"], _shade(v["f"])) for v in screw] == [("Front", 200), ("Angle", 200), ("Head", 200), ("Packed", 104)]
    assert [(v["l"], _shade(v["f"])) for v in plate] == [("Angle", 150), ("Front", 10), ("Packed", 105)]
    assert (_shade(data["sets"]["b_mid"]["l"]), _shade(data["sets"]["hero"]["l"])) == (220, 10)
    assert _shade(data["position"]["L"]["bone"]["f"]) == 90 and data["position"]["R"]["plates"][0]["p"] == "160-1"


def test_without_apply_it_only_reports(tree, capsys):
    ir.main(["--apply"])
    before = _files()
    _pair(tree / "pairs", "160-1", 160)
    capsys.readouterr()
    assert ir.main([]) == 0
    out = capsys.readouterr().out
    assert _files() == before
    assert "160-1 Angle" in out and "GS-1" not in out


def test_running_again_changes_nothing(tree, capsys):
    ir.main(["--apply"])
    before = _files()
    capsys.readouterr()
    ir.main(["--apply"])
    assert _files() == before and "no change" in capsys.readouterr().out


def test_replaced_pictures_are_removed(tree):
    ir.main(["--apply"])
    old = _published()["parts"]["160-1"][0]["f"]
    _pair(tree / "pairs", "160-1", 160)
    ir.main(["--apply"])
    data = _published()
    used = {v[k] for views in data["parts"].values() for v in views for k in "cf"} | {s[k] for s in data["sets"].values() for k in "sl"}
    used |= {m[k]["f"] for m in data["position"].values() for k in ("bone", "silver", "anod")}
    assert old not in used and set(_files()) == used | {"img/renders.json"}


def _drop_folder(tree):
    for f in (tree / "pairs").iterdir():
        f.unlink()
    (tree / "pairs").rmdir()


@pytest.mark.parametrize("damage, message", [
    (_drop_folder, "pairs"),
    (lambda t: (t / "screws" / "GS-1_head-f.webp").unlink(), "GS-1_head-f.webp"),
    (lambda t: [(t / "screws" / f"GS-1_head-{k}.webp").unlink() for k in "cf"], "GS-1_head-c.webp"),
    (lambda t: _pair(t / "packs", "160-9", 5), "160-9"),
    (lambda t: (t / "banners" / "b_mid-2200.webp").unlink(), "b_mid-2200.webp"),
    (lambda t: (t / "base" / "r" / "160-1_Front-f.webp").unlink(), "160-1_Front-f.webp"),
], ids=["folder", "half-pair", "screw-view", "unknown-part", "banner", "base"])
def test_an_incomplete_source_stops_before_anything_is_written(tree, damage, message):
    ir.main(["--apply"])
    before = _files()
    damage(tree)
    with pytest.raises(SystemExit, match=message):
        ir.main(["--apply"])
    assert _files() == before


def test_going_back_to_an_earlier_picture_is_reported(tree, capsys):
    """The packed picture of 160-1 leaves its folder: the older one of the base list would show again."""
    ir.main(["--apply"])
    for k in "cf":
        (tree / "packs" / f"160-1-{k}.webp").unlink()
    capsys.readouterr()
    ir.main([])
    assert "160-1 Packed" in capsys.readouterr().out
