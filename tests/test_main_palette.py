import re
from pathlib import Path

import pytest

from conftest import REPO, contrast, open_page

LEGACY = ["#ff6845", "#ff684d", "#edf2a1", "#e8f29c", "#c73b1b", "#775106", "#772718"]
SCENES = "work partnership operations brand practice ai about".split()

JS_EFFECTIVE = """
(sel) => {
  const parse = c => { const m = c.match(/rgba?\\(([^)]+)\\)/); const p = m[1].split(',').map(Number); return {r:p[0],g:p[1],b:p[2],a:p.length>3?p[3]:1}; };
  const el = document.querySelector(sel);
  if (!el) return null;
  let bg = null, n = el;
  while (n) { const c = parse(getComputedStyle(n).backgroundColor); if (c.a > 0.95) { bg = c; break; } n = n.parentElement; }
  if (!bg) bg = {r:255,g:255,b:255};
  const fg = parse(getComputedStyle(el).color);
  return {fg:[fg.r,fg.g,fg.b], bg:[bg.r,bg.g,bg.b]};
}
"""


def _hex(rgb):
    return "#%02X%02X%02X" % tuple(int(round(v)) for v in rgb)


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
