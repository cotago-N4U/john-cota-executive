import re
from pathlib import Path

import pytest

from conftest import JS_EFFECTIVE, REPO, contrast, hex_of as _hex, open_page

LEGACY = ["#ff6845", "#ff684d", "#edf2a1", "#e8f29c", "#c73b1b", "#775106", "#772718"]
SCENES = "work partnership operations brand practice ai about".split()

def test_no_legacy_hex():
    hits = []
    for f in list(REPO.glob("*.html")) + list(REPO.glob("*.css")) + list(REPO.glob("*.js")):
        text = f.read_text(encoding="utf-8").lower()
        for hexval in LEGACY:
            if hexval in text:
                hits.append((f.name, hexval))
    assert not hits, hits


@pytest.mark.parametrize("scene", SCENES)
def test_scene_contrast(scene):
    page, errors = open_page("main", f"/#{scene}")
    page.wait_for_timeout(300)
    h1 = page.evaluate(JS_EFFECTIVE, f"#{scene} h1") or page.evaluate(JS_EFFECTIVE, ".scene:not([hidden]) h1")
    assert h1, "no h1 in scene"
    assert contrast(_hex(h1["fg"]), _hex(h1["bg"])) >= 3.0, ("h1", h1)
    p = page.evaluate(JS_EFFECTIVE, f"#{scene} p") or page.evaluate(JS_EFFECTIVE, ".scene:not([hidden]) p")
    assert contrast(_hex(p["fg"]), _hex(p["bg"])) >= 4.5, ("p", p)
    # coloured accent words inside the heading must stay legible too
    if page.locator(f"#{scene} h1 em").count():
        em = page.evaluate(JS_EFFECTIVE, f"#{scene} h1 em")
        assert contrast(_hex(em["fg"]), _hex(em["bg"])) >= 3.0, ("h1 em", em)
