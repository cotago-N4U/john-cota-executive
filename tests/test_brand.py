import re
from html.parser import HTMLParser

import pytest
from PIL import Image

from conftest import REPO, SITE_ROOTS, contrast

SPEC = {
    "--ink": "#0E1016", "--cyan": "#1FB5FF", "--ultraviolet": "#6A3DFF",
    "--pink": "#FF3D8B", "--paper": "#F4F6FA",
    "--logo-cyan": "#25AAE1", "--logo-charcoal": "#3A3A3C", "--logo-gray": "#6D6E71",
}
SOURCE = REPO / "shared" / "brand.css"


def _tokens():
    css = SOURCE.read_text()
    return {k: v.upper() for k, v in re.findall(r"(--[a-z-]+)\s*:\s*(#[0-9a-fA-F]{6})", css)}


def test_brand_css_identical_in_three_places():
    src = SOURCE.read_bytes()
    assert (REPO / "brand.css").read_bytes() == src
    assert (REPO / "portfolio" / "brand.css").read_bytes() == src


def test_tokens_match_spec():
    tokens = _tokens()
    for name, value in SPEC.items():
        assert tokens.get(name) == value.upper(), name


@pytest.mark.parametrize("fg,bg,minimum", [
    ("--ink", "--paper", 4.5), ("--paper", "--ink", 4.5), ("--ink", "--cyan", 4.5),
    ("--paper", "--ultraviolet", 4.5), ("--ink", "--pink", 4.5), ("--pink", "--ink", 4.5),
    ("--ultraviolet", "--ink", 3.0),  # large display text only
])
def test_contrast_pairs(fg, bg, minimum):
    t = _tokens()
    assert contrast(t[fg], t[bg]) >= minimum, (fg, bg, contrast(t[fg], t[bg]))


class _Icons(HTMLParser):
    def __init__(self):
        super().__init__()
        self.icons = []
        self.brand_css_before_site = None
        self._order = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "link":
            rel = a.get("rel", "")
            if "icon" in rel:
                self.icons.append((rel, a.get("href")))
            if rel == "stylesheet" and a.get("href"):
                self._order.append(a["href"])

    def css_order(self):
        return self._order


def _parse(site):
    p = _Icons()
    p.feed((SITE_ROOTS[site] / "index.html").read_text(encoding="utf-8"))
    return p


@pytest.mark.parametrize("site", ["main", "portfolio"])
def test_icon_links_resolve(site):
    p = _parse(site)
    rels = [r for r, _ in p.icons]
    assert "icon" in rels
    assert any("apple-touch-icon" in r for r in rels)
    for _, href in p.icons:
        assert (SITE_ROOTS[site] / href).exists(), href


@pytest.mark.parametrize("site", ["main", "portfolio"])
def test_brand_css_linked_before_site_stylesheet(site):
    order = _parse(site).css_order()
    assert "brand.css" in order
    assert order.index("brand.css") < order.index("styles.css")


@pytest.mark.parametrize("site", ["main", "portfolio"])
def test_identity_pngs_and_favicon(site):
    root = SITE_ROOTS[site]
    assert (root / "favicon.ico").exists()
    assert Image.open(root / "assets/identity/cota-go-240.png").size == (240, 240)
    assert Image.open(root / "assets/identity/cota-go-512.png").size == (512, 512)
    apple = Image.open(root / "assets/identity/apple-touch-icon.png")
    assert apple.size == (180, 180)
    assert apple.mode == "RGB" or apple.getchannel("A").getextrema()[0] == 255  # opaque
    assert Image.open(root / "assets/identity/cota-go-512.png").mode == "RGBA"
