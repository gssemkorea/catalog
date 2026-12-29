"""Part-number corrections approved 2026-12-29 (docs/DEV_NOTES.md section 7)."""
import re

import pytest

from tests.conftest import TEMPLATE



def _cards(part):
    return re.findall(rf'<div class="card item" data-d="([^"]*)" data-p="{part}".*?</button><div class="pn">([^<]*)</div><div class="desc">([^<]*)</div>', TEMPLATE, re.S)


def _thickness(part):
    return re.findall(rf'<div class="card item" data-d="[^"]*" data-p="{part}"(?:(?!class="card).)*?<span class="tk">([^<]*)</span>', TEMPLATE, re.S)


def test_mid_l_plate_uses_registered_number():
    assert "160-2013" not in TEMPLATE
    assert _cards("160-0213") == [("mid plate l-type left 4 hole 13mm", "160-0213", "Mid Plate L-type Left 4 Hole 13mm")]


@pytest.mark.parametrize("thin,thick", [("200-1008", "210-1008"), ("200-0010", "210-0010")])
def test_each_thickness_has_its_own_number(thin, thick):
    assert _thickness(thin) == ["0.8t"]
    assert _thickness(thick) == ["1.0t"]
    # shape view: variant rows and the card title agree with the SKU view
    rows = re.findall(r'<span class=tk>([^<]*)</span><span class="vp">([^<]*)</span>', TEMPLATE)
    assert ("0.8t", thin) in rows and ("1.0t", thick) in rows and ("1.0t", thin) not in rows
    assert f"{thin}, {thin}" not in TEMPLATE and f"{thin}, {thick}" in TEMPLATE


@pytest.mark.parametrize("part,size", [("160-3050", "small"), ("160-3060", "medium")])
def test_double_square_sizes_match_the_parts(part, size):
    assert _cards(part) == [(f"mid plate double sq 6 hole {size}", part, f"Mid Plate Double SQ 6 Hole {size}")]
    subs = set(re.findall(rf'data-title="{part}" data-sub="([^"]*)"', TEMPLATE))
    assert subs == {f"Mid Plate Double SQ 6 Hole {size}"}
