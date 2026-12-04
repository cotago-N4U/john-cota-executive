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


ALL_TEXT_JS = """
() => {
  const parse = c => { let k = c.match(/color\\(srgb ([^)]+)\\)/); if (k) { const q = k[1].split('/')[0].trim().split(/\\s+/).map(Number); return {r:q[0]*255,g:q[1]*255,b:q[2]*255,a:k[1].includes('/')?Number(k[1].split('/')[1]):1}; } const m = c.match(/rgba?\\(([^)]+)\\)/); if(!m) return null; const p = m[1].split(',').map(Number); return {r:p[0],g:p[1],b:p[2],a:p.length>3?p[3]:1}; };
  const mix = (f,b,a) => ({r:f.r*a+b.r*(1-a), g:f.g*a+b.g*(1-a), b:f.b*a+b.b*(1-a)});
  const scene = document.body;
  const out = [];
  const walker = document.createTreeWalker(scene, NodeFilter.SHOW_TEXT);
  const seen = new Set();
  while (walker.nextNode()) {
    const t = walker.currentNode; if (!t.textContent.trim()) continue;
    const el = t.parentElement; if (seen.has(el) || el.closest('[aria-hidden="true"]')) continue; seen.add(el);
    const r = el.getBoundingClientRect(); if (!r.width || !r.height) continue;
    const cs = getComputedStyle(el); if (cs.visibility==='hidden') continue;
    let op = 1, n = el, bg = null, img = false;
    while (n) { const s = getComputedStyle(n); op *= parseFloat(s.opacity);
      if (s.backgroundImage !== 'none') img = true;
      if (!bg) { const c = parse(s.backgroundColor); if (c && c.a > .95) bg = c; }
      n = n.parentElement; }
    if (img || el.closest('img,video,svg,canvas,figure')) continue;
    if (!bg) bg = {r:255,g:255,b:255};
    const f = parse(cs.color);
    const eff = mix(f, bg, f.a*op);
    out.push({sel: el.tagName.toLowerCase()+'.'+String(el.className).split(' ')[0], text: el.textContent.trim().slice(0,30),
      size: parseFloat(cs.fontSize), weight: parseInt(cs.fontWeight), fg:[eff.r,eff.g,eff.b], bg:[bg.r,bg.g,bg.b]});
  }
  return out;
}
"""


@pytest.mark.parametrize("scene", SCENES)
def test_every_text_element_meets_wcag_aa(scene):
    """Opacity and alpha are blended in; decorative aria-hidden marks are exempt.
    (Final-review I-3: the sampled test above missed small notes and an eyebrow on the ultraviolet scene.)"""
    page, _ = open_page("main", f"/#{scene}", 1440, 900, reduced_motion=True)
    page.wait_for_timeout(300)
    failures = []
    for x in page.evaluate(ALL_TEXT_JS):
        large = x["size"] >= 24 or (x["size"] >= 18.66 and x["weight"] >= 700)
        need = 3.0 if large else 4.5
        ratio = contrast(_hex(x["fg"]), _hex(x["bg"]))
        if ratio < need:
            failures.append((x["sel"], x["text"], round(ratio, 2), need))
    assert failures == [], failures
