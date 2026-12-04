from conftest import REPO, open_page

WORKS = [
    ("Us Kids", "Oil on canvas · 1998"),
    ("Half Real", "Acrylic on canvas · 1993"),
    ("Shaker", "Pen on paper · 1996"),
    ("Grace & Vero", "Acrylic on canvas · 1994"),
    ("Her & Her", "Gouache on paper · 1997"),
]
BRIDGE = ["Photography", "Notice the world", "→", "Painting", "Interpret the world", "→",
          "Leadership", "Help shape the world"]
WALL = ".handmade-gallery"
WORK = ".handmade-gallery figure"


def _open(javascript=True, reduced_motion=True, width=1440, height=900):
    page, errors = open_page("main", "/#practice", width, height, reduced_motion=reduced_motion,
                             javascript=javascript)
    page.wait_for_timeout(300)
    return page, errors


def _opacity(page, index):
    return float(page.eval_on_selector_all(f"{WORK} figcaption", f"els => getComputedStyle(els[{index}]).opacity"))


def test_five_works_with_exact_metadata():
    page, _ = _open()
    works = page.locator(WORK)
    assert works.count() == 5
    got = [(works.nth(i).locator("figcaption strong").text_content().strip(),
            works.nth(i).locator("figcaption span").text_content().strip()) for i in range(5)]
    assert got == WORKS
    for i in range(5):
        assert (works.nth(i).locator("img").get_attribute("alt") or "").strip()


def test_details_hidden_at_rest_when_scripted():
    page, _ = _open()
    assert page.eval_on_selector(WALL, "e => e.classList.contains('wall-ready')")
    assert all(_opacity(page, i) == 0 for i in range(5))


def test_details_visible_on_focus_without_hover():
    page, _ = _open()
    page.locator(WALL).scroll_into_view_if_needed()
    page.focus(f"{WORK}:nth-child(2)")
    page.wait_for_timeout(100)
    assert _opacity(page, 1) == 1
    assert _opacity(page, 0) == 0
    assert page.evaluate("document.activeElement.tagName") == "FIGURE"


def test_details_visible_on_hover():
    page, _ = _open()
    page.locator(f"{WORK}:nth-child(3)").scroll_into_view_if_needed()
    page.hover(f"{WORK}:nth-child(3)")
    page.wait_for_timeout(100)
    assert _opacity(page, 2) == 1


def test_every_work_is_reachable_by_keyboard():
    page, _ = _open()
    assert page.locator(f'{WORK}[tabindex="0"]').count() == 5


def test_closing_line_kept():
    page, _ = _open()
    got = [t.strip() for t in page.locator(".handmade-bridge > *").all_text_contents()]
    assert got == BRIDGE


def test_javascript_off_shows_all_details():
    page, _ = _open(javascript=False)
    assert page.locator(WORK).count() == 5
    assert all(_opacity(page, i) == 1 for i in range(5))
    assert not page.eval_on_selector(WALL, "e => e.classList.contains('wall-ready')")


def _outside_hover_blocks(css):
    out, i = [], 0
    marker = "@media (hover:hover){"
    while True:
        j = css.find(marker, i)
        if j < 0:
            out.append(css[i:])
            return "".join(out)
        out.append(css[i:j])
        depth, k = 1, j + len(marker)
        while depth and k < len(css):
            depth += {"{": 1, "}": -1}.get(css[k], 0)
            k += 1
        i = k


def test_hiding_only_where_hover_exists():
    # Touch devices cannot hover, so hiding the details must sit inside (hover:hover).
    css = (REPO / "exhibits.css").read_text()
    assert "@media (hover:hover){" in css
    outside = _outside_hover_blocks(css)
    assert "wall-ready" not in outside or "opacity:0" not in outside.split("wall-ready", 1)[1].split("}")[0]
    inside = css.split("@media (hover:hover){", 1)[1]
    assert "figcaption" in inside and "opacity:0" in inside


def test_no_overflow_at_320():
    page, errors = _open(width=320, height=700)
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    assert errors == []
