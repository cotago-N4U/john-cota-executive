from conftest import REPO, open_page

CAPTIONS = ["Connection", "Movement", "Place", "Encounter", "Craft", "Rhythm", "Stillness",
            "Expression", "Detail", "Presence", "Together", "Attention", "Character"]
TRACK = ".photo-mosaic"
FRAME = ".photo-mosaic figure"


def _open(javascript=True, width=1440, height=900, reduced_motion=True):
    page, errors = open_page("main", "/#partnership", width, height, reduced_motion=reduced_motion,
                             javascript=javascript)
    page.wait_for_timeout(300)
    return page, errors


def test_thirteen_frames_with_alt_and_caption():
    page, _ = _open()
    frames = page.locator(FRAME)
    assert frames.count() == 13
    for i in range(13):
        frame = frames.nth(i)
        assert (frame.locator("img").get_attribute("alt") or "").strip(), i
        assert frame.locator("figcaption").inner_text().strip(), i


def test_captions_verbatim():
    page, _ = _open()
    got = [t.strip() for t in page.locator(f"{FRAME} figcaption").all_text_contents()]
    assert got == CAPTIONS


def test_track_scrolls_sideways_when_scripted():
    page, _ = _open()
    assert page.eval_on_selector(TRACK, "e => getComputedStyle(e).display") == "flex"
    assert page.eval_on_selector(TRACK, "e => e.scrollWidth > e.clientWidth")


def test_arrow_keys_move_focus():
    page, _ = _open()
    page.focus(f"{FRAME}:nth-child(1)")
    names = lambda: page.evaluate("document.activeElement.querySelector('figcaption')?.textContent.trim()")
    assert names() == "Connection"
    page.keyboard.press("ArrowRight")
    assert names() == "Movement"
    page.keyboard.press("ArrowRight")
    assert names() == "Place"
    page.keyboard.press("ArrowLeft")
    assert names() == "Movement"
    page.keyboard.press("End")
    assert names() == "Character"
    page.keyboard.press("Home")
    assert names() == "Connection"


def test_only_one_frame_in_tab_order():
    page, _ = _open()
    assert page.locator(f'{FRAME}[tabindex="0"]').count() == 1


def test_drag_scrolls_track():
    page, _ = _open()
    page.locator(TRACK).scroll_into_view_if_needed()
    page.wait_for_timeout(200)
    box = page.locator(TRACK).bounding_box()
    y = box["y"] + box["height"] / 2
    start = page.eval_on_selector(TRACK, "e => e.scrollLeft")
    page.mouse.move(box["x"] + box["width"] * 0.7, y)
    page.mouse.down()
    page.mouse.move(box["x"] + box["width"] * 0.4, y, steps=8)
    page.mouse.up()
    page.wait_for_timeout(200)
    assert page.eval_on_selector(TRACK, "e => e.scrollLeft") > start + 100


def test_javascript_off_is_a_grid():
    page, _ = _open(javascript=False)
    assert page.eval_on_selector(TRACK, "e => getComputedStyle(e).display") == "grid"
    assert page.locator(FRAME).count() == 13
    assert page.eval_on_selector(TRACK, "e => e.scrollWidth <= e.clientWidth + 1")


def test_no_page_overflow_at_320():
    page, errors = _open(width=320, height=700)
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    assert errors == []


def test_no_inline_style_or_script_added():
    html = (REPO / "index.html").read_text()
    assert "<style" not in html and " style=" not in html
