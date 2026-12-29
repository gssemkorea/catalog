"""A build with missing sources must leave the published images untouched."""
import json

import pytest
from PIL import Image

from tools import build_assets, config, freeze


@pytest.fixture
def tree(tmp_path, monkeypatch):
    """A miniature asset tree: one published product image, one product key, one banner."""
    out = tmp_path / "img"
    (out / "products").mkdir(parents=True)
    old = out / "products" / "A-1-400.00000000.webp"
    old.write_bytes(b"published")
    legacy = tmp_path / "legacy"
    legacy.mkdir()
    src = tmp_path / "src"
    src.mkdir()
    banners = tmp_path / "banners.json"
    banners.write_text(json.dumps({"hero": {"src": "hero.png", "license": "unverified"}}), encoding="utf-8")
    keys = tmp_path / "keys.txt"
    keys.write_text("A-1\n", encoding="utf-8")
    for name, value in {
        "ROOT": tmp_path, "OUT": out, "MANIFEST": out / "manifest.json", "CACHE": out / ".cache.json",
        "REPORT": out / "report.txt", "MISSING": out / "missing.txt", "PRODUCT_SRC": src, "LEGACY": legacy,
        "LOGO_SRC": src / "logo.png", "BANNERS_JSON": banners, "OVERRIDES_JSON": tmp_path / "none.json",
        "REQUIRED_KEYS": keys,
    }.items():
        monkeypatch.setattr(config, name, value)
    config.MANIFEST.write_text(json.dumps({"products": {"A-1": {"t": "img/products/" + old.name}}}), encoding="utf-8")
    return tmp_path, old


def _png(path, size=(64, 32)):
    Image.new("RGBA", size, (255, 255, 255, 255)).save(path)


def test_missing_product_photo_aborts_before_touching_output(tree):
    root, old = tree
    _png(root / "hero.png")
    _png(config.LOGO_SRC)
    before = config.MANIFEST.read_bytes()
    assert build_assets.main([]) == 1
    assert old.exists(), "published image was deleted"
    assert config.MANIFEST.read_bytes() == before


def test_missing_banner_source_aborts_before_touching_output(tree):
    root, old = tree
    _png(config.PRODUCT_SRC / "A-1.png")
    _png(config.LOGO_SRC)
    before = config.MANIFEST.read_bytes()
    assert build_assets.main([]) == 1
    assert old.exists(), "published image was deleted"
    assert config.MANIFEST.read_bytes() == before


def test_partial_build_keeps_unverified_license_count(tree):
    root, _ = tree
    _png(root / "hero.png")
    _png(config.PRODUCT_SRC / "A-1.png")
    _png(config.LOGO_SRC)
    assert build_assets.main([]) == 0
    assert build_assets.main(["--only", "products"]) == 0
    assert json.loads(config.MANIFEST.read_text(encoding="utf-8"))["license_unverified"] == 1


def test_source_paths_follow_the_workspace_folder():
    workspace = config.ROOT.parent
    for p in (config.PRODUCT_SRC, config.LOGO_SRC):
        assert p.is_relative_to(workspace), p


def test_freeze_fails_when_a_static_file_is_missing(tmp_path, monkeypatch):
    real = freeze.create_app

    def broken(cfg):
        app = real(cfg)
        first = next(iter(app.extensions["renders"]["parts"].values()))
        first[0]["f"] = "img/render/gone-full.00000000.webp"
        return app

    monkeypatch.setattr(freeze, "create_app", broken)
    with pytest.raises(SystemExit, match="gone-full"):
        freeze.freeze(tmp_path / "dist")
