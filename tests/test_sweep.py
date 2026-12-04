"""Cross-site sweep: every site, every width. Screenshots land in preview-checks/sweep/."""
import pytest
from conftest import REPO, open_page

SITES = ["main", "portfolio"]
WIDTHS = [1440, 1024, 768, 390, 320]
SHOTS = REPO / "preview-checks" / "sweep"
FOCUS_CAP = 400


def _settle(page):
    page.wait_for_timeout(250)


@pytest.mark.parametrize("site", SITES)
@pytest.mark.parametrize("width", WIDTHS)
def test_no_horizontal_overflow(site, width):
    page, errors = open_page(site, "/", width, 900, reduced_motion=True)
    _settle(page)
    SHOTS.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=str(SHOTS / f"{site}-{width}.png"), full_page=True)
    over = page.evaluate("""() => {
      const w = window.innerWidth, bad = [];
      for (const el of document.querySelectorAll('body *')) {
        const r = el.getBoundingClientRect();
        if (r.width && r.right > w + 1 && getComputedStyle(el).position !== 'fixed'
            && !el.closest('[class*="track"],[class*="sheet"],[class*="gallery"],[class*="mosaic"]')) bad.push(el.tagName + '.' + el.className);
      }
      return {scroll: document.documentElement.scrollWidth, w, bad: bad.slice(0, 5)};
    }""")
    assert over["scroll"] <= over["w"], over


@pytest.mark.parametrize("site", SITES)
@pytest.mark.parametrize("width", WIDTHS)
def test_no_console_errors(site, width):
    page, errors = open_page(site, "/", width, 900)
    _settle(page)
    assert errors == []


@pytest.mark.parametrize("site", SITES)
def test_reduced_motion_has_no_running_animations(site):
    page, _ = open_page(site, "/", 1440, 900, reduced_motion=True)
    _settle(page)
    running = page.evaluate("document.getAnimations().map(a => a.playState + ':' + (a.animationName || a.transitionProperty || ''))")
    assert running == []


@pytest.mark.parametrize("site", SITES)
@pytest.mark.parametrize("width", [1440, 390])
def test_fonts_blocked_still_readable(site, width):
    page, errors = open_page(site, "/", width, 900, reduced_motion=True, block_fonts=True)
    _settle(page)
    info = page.evaluate("""() => {
      const out = [];
      for (const sel of ['body', 'h1', 'p']) {
        const el = document.querySelector(sel); if (!el) continue;
        const cs = getComputedStyle(el);
        out.push({sel, family: cs.fontFamily, opacity: cs.opacity, visible: cs.visibility});
      }
      return {out, scroll: document.documentElement.scrollWidth, w: window.innerWidth,
              text: document.body.innerText.trim().length};
    }""")
    assert info["scroll"] <= info["w"], info
    assert info["text"] > 200
    for item in info["out"]:
        assert item["visible"] == "visible" and float(item["opacity"]) > 0
        assert any(g in item["family"].lower() for g in ("sans-serif", "serif", "monospace", "system-ui", "helvetica", "arial")), item
    assert errors == []


@pytest.mark.parametrize("site", SITES)
@pytest.mark.parametrize("width", [1280, 640])
def test_text_zoom_200_no_overflow(site, width):
    page, _ = open_page(site, "/", width, 900, reduced_motion=True)
    page.evaluate("document.documentElement.style.fontSize = '200%'")
    _settle(page)
    SHOTS.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=str(SHOTS / f"{site}-zoom200-{width}.png"), full_page=True)
    scroll, w = page.evaluate("[document.documentElement.scrollWidth, window.innerWidth]")
    assert scroll <= w, (scroll, w)


@pytest.mark.parametrize("site", SITES)
def test_focus_ring_visible(site):
    page, _ = open_page(site, "/", 1440, 900, reduced_motion=True)
    _settle(page)
    page.evaluate("window.__seen = new WeakSet()")
    seen, missing = 0, []
    for _ in range(FOCUS_CAP):
        page.keyboard.press("Tab")
        info = page.evaluate("""() => {
          const el = document.activeElement;
          if (!el || el === document.body) return null;
          if (window.__seen.has(el)) return {wrapped: true};
          window.__seen.add(el);
          const cs = getComputedStyle(el);
          const key = el.tagName + '|' + (el.className || '') + '|' + (el.getAttribute('href') || el.textContent.trim().slice(0, 30));
          const outline = cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) > 0;
          return {key, ok: outline || cs.boxShadow !== 'none'};
        }""")
        if info is None:
            continue
        if info.get("wrapped"):
            break
        seen += 1
        if not info["ok"]:
            missing.append(info["key"])
    assert seen >= 8, f"only reached {seen} focusable elements"
    assert missing == [], missing


@pytest.mark.parametrize("width", [1440, 390])
def test_heading_marker_fill_stays_within_its_line(width):
    """A filled <em> is as tall as its font's content area; if the heading's
    line-height is shorter, the fill paints over the line above (descenders get cut)."""
    page, _ = open_page("portfolio", "/", width, 900, reduced_motion=True)
    _settle(page)
    rows = page.evaluate("""() => [...document.querySelectorAll('h2 em, h1 em')].flatMap(em => {
      const bg = getComputedStyle(em).backgroundColor;
      if (bg === 'rgba(0, 0, 0, 0)' || bg === 'transparent') return [];
      const lh = parseFloat(getComputedStyle(em.parentElement).lineHeight);
      return [...em.getClientRects()].map(r => ({text: em.textContent.slice(0, 24), fill: r.height, lineHeight: lh}));
    })""")
    assert rows, "expected at least one filled marker"
    bad = [r for r in rows if r["fill"] > r["lineHeight"] + 1]
    assert bad == [], bad
