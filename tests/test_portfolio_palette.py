import pytest

from conftest import JS_EFFECTIVE, SITE_ROOTS, contrast, hex_of, open_page

P = SITE_ROOTS["portfolio"]
LEGACY = ["#ff6845", "#ff684d", "#edf2a1", "#e8f29c", "#c73b1b", "#775106", "#772718",
          "#ebe7df", "#1646dd", "#5a214e", "#e7b3d2", "#e1efba", "#fffdf8"]
LEGACY_RGB = ["235,231,223", "235, 231, 223"]
LINKS = ["Selected samples", "Current work", "Contact", "cotago.co ↗"]


def test_no_legacy_hex_portfolio():
    hits = []
    for f in list(P.glob("*.html")) + list(P.glob("*.css")) + list(P.glob("*.js")):
        text = f.read_text(encoding="utf-8").lower()
        hits += [(f.name, v) for v in LEGACY + LEGACY_RGB if v in text]
    assert not hits, hits


def test_header_has_mark_and_four_links():
    page, errors = open_page("portfolio")
    mark = page.locator(".site-header img[src*='cota-go']")
    assert mark.count() == 1
    assert mark.evaluate("e => e.complete && e.naturalWidth > 0")
    assert mark.get_attribute("alt") is not None
    got = [" ".join(t.split()) for t in page.locator(".site-header nav a").all_text_contents()]
    assert got == LINKS
    assert page.get_attribute(".site-header nav a:last-child", "href") == "https://cotago.co/"
    assert errors == []


def test_mark_sits_on_a_light_plate():
    page, _ = open_page("portfolio")
    plate = page.evaluate(JS_EFFECTIVE, ".site-header img[src*='cota-go']")
    assert contrast(hex_of(plate["bg"]), "#3A3A3C") >= 4.5, plate


CHECKS = [
    (".hero h1", 3.0), (".hero h1 em", 3.0), (".hero-note p", 4.5),
    (".samples h2", 3.0), (".samples h2 em", 3.0), (".samples-heading > p", 4.5),
    (".sample-card .sample-copy h3", 4.5), (".sample-card .sample-copy p", 4.5),
    (".current h3", 3.0), (".current .project-summary", 4.5), (".current .eyebrow", 4.5),
    (".reel-card h3", 4.5), (".reel-card p", 4.5),
    (".contact h2", 3.0), (".contact h2 em", 3.0), (".contact a", 4.5),
    (".site-header nav a", 4.5), (".site-header .wordmark", 4.5), ("footer", 4.5),
]


@pytest.mark.parametrize("selector,minimum", CHECKS)
def test_portfolio_contrast(selector, minimum):
    page, _ = open_page("portfolio", "/", 1440, 900, reduced_motion=True)
    page.wait_for_timeout(200)
    found = page.evaluate(JS_EFFECTIVE, selector)
    assert found, f"missing {selector}"
    ratio = contrast(hex_of(found["fg"]), hex_of(found["bg"]))
    assert ratio >= minimum, (selector, ratio, found)
