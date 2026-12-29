import json
import re
from pathlib import Path

import pytest

from catalog import create_app
from tools import config

TEMPLATE = (config.ROOT / "catalog" / "templates" / "catalog.html").read_text(encoding="utf-8")


@pytest.fixture(scope="session")
def app():
    return create_app({"TESTING": True})


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture(scope="session")
def manifest():
    if not config.MANIFEST.exists():
        pytest.skip("manifest.json not built yet (run tools/build_assets.py)")
    return json.loads(config.MANIFEST.read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def renders():
    return json.loads(config.RENDERS.read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def template_keys():
    """Every part the template asks pic() for, plus every data-r on a card/zoom."""
    pic_keys = set(re.findall(r"\{\{ pic\('([^']+)'", TEMPLATE))
    data_keys = set(re.findall(r'<(?:div class="card|button type="button" class="zoom")[^<>]*data-r="([^"]*)"', TEMPLATE))
    return pic_keys, data_keys
