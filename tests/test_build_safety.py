"""An export with a missing file must stop instead of publishing a broken page."""
import pytest

from tools import freeze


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
