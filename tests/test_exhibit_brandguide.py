from conftest import open_page

STEPS = ["Foundation", "Architecture", "Partnership", "Expression", "Application"]
NOTE = ("Authentic excerpts from the L.A. Care Health Plan Branding Standards & Marketing Style "
        "Guide, updated March 2019. The guide documents an organizational brand system; John’s "
        "role remains framed as brand and creative leadership rather than sole authorship of "
        "every element.")
TRACK = ".brand-artifact-track"
STEP = ".flip-steps button"
FIG = ".brand-artifact"


def _open(javascript=True, reduced_motion=True, width=1440, height=900):
    page, errors = open_page("main", "/#brand", width, height, reduced_motion=reduced_motion,
                             javascript=javascript)
    page.wait_for_timeout(300)
    return page, errors


def _pressed(page):
    return [page.locator(STEP).nth(i).get_attribute("aria-pressed") for i in range(5)]


def _visible_figures(page):
    return page.eval_on_selector_all(FIG, "els => els.filter(e => getComputedStyle(e).display !== 'none').length")


def test_five_steps_in_order():
    page, _ = _open()
    got = [t.strip() for t in page.locator(STEP).all_text_contents()]
    assert got == STEPS
    labels = [t.strip() for t in page.locator(f"{FIG} figcaption .micro").all_text_contents()]
    assert [l.split("/")[-1].strip() for l in labels] == STEPS


def test_step_buttons_use_aria_pressed():
    page, _ = _open()
    assert _pressed(page) == ["true", "false", "false", "false", "false"]
    page.locator(STEP).nth(2).click()
    assert _pressed(page) == ["false", "false", "true", "false", "false"]
    assert _visible_figures(page) == 1
    shown = page.eval_on_selector_all(FIG, "els => els.findIndex(e => getComputedStyle(e).display !== 'none')")
    assert shown == 2


def test_arrow_keys_change_step():
    page, _ = _open()
    page.focus(f"{STEP}:nth-child(1)")
    page.keyboard.press("ArrowRight")
    assert _pressed(page) == ["false", "true", "false", "false", "false"]
    assert page.evaluate("document.activeElement.textContent.trim()") == "Architecture"
    page.keyboard.press("ArrowLeft")
    assert _pressed(page)[0] == "true"
    page.keyboard.press("End")
    assert _pressed(page)[4] == "true"
    page.keyboard.press("Home")
    assert _pressed(page)[0] == "true"
    page.keyboard.press("ArrowLeft")
    assert _pressed(page)[4] == "true"


def test_real_images_with_alt_stay_in_place():
    page, _ = _open()
    imgs = page.locator(f"{FIG} img")
    assert imgs.count() == 5
    for i in range(5):
        assert (imgs.nth(i).get_attribute("alt") or "").strip()
        assert imgs.nth(i).get_attribute("src").startswith("assets/brand/guide-2019-")


def test_javascript_off_lists_all_steps():
    page, _ = _open(javascript=False)
    assert page.locator(STEP).count() == 0
    assert _visible_figures(page) == 5
    assert page.locator(f"{FIG} figcaption strong").count() == 5


def test_excerpt_labels_kept():
    page, _ = _open()
    assert " ".join(page.locator(".brand-artifact-note").text_content().split()) == NOTE


def test_no_overflow_at_320():
    page, errors = _open(width=320, height=700)
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    assert errors == []
