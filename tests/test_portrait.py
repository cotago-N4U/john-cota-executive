import subprocess

from conftest import REPO, open_page

HERO_ALT = "John Cota smiling against a softly blurred background"
ABOUT_ALT = "John Cota in a front-facing portrait with a softly blurred background"


def test_portrait_assets_unchanged():
    out = subprocess.run(
        ["git", "diff", "--name-only", "de7deb2", "--", "assets/portraits"],
        cwd=REPO, capture_output=True, text=True, check=True,
    ).stdout.strip()
    assert out == ""


def test_portrait_alt_text_verbatim():
    page, _ = open_page("main")
    assert page.get_attribute("img.hero-portrait", "alt") == HERO_ALT
    assert page.get_attribute("img.contact-portrait", "alt") == ABOUT_ALT


def test_ring_present_hero_and_about():
    page, _ = open_page("main")
    for img in ("img.hero-portrait", "img.contact-portrait"):
        frame = page.locator(f".portrait-frame:has({img})")
        assert frame.count() == 1, img
        ring = frame.locator("span.portrait-ring")
        assert ring.count() == 1, img
        assert ring.get_attribute("aria-hidden") == "true"


def test_hero_portrait_is_circular():
    page, _ = open_page("main", width=1440, height=900)
    box = page.locator("img.hero-portrait").bounding_box()
    assert abs(box["width"] - box["height"]) < 2
    radius = page.eval_on_selector("img.hero-portrait", "e => getComputedStyle(e).borderRadius")
    assert radius in ("50%", "9999px", "999px") or radius.endswith("%")


def test_no_overflow_at_320():
    for hash_ in ("/", "/#about"):
        page, errors = open_page("main", hash_, 320, 700)
        page.wait_for_timeout(200)
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), hash_
        assert errors == []
