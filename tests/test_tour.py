from conftest import REPO, open_page

BAR = ".tour-controls"
NEXT = ".tour-next"
RAIL = '[role="progressbar"]'


def _into_tour(page, beat="partnership"):
    page.evaluate(f"document.querySelector('[data-beat=\"{beat}\"]').scrollIntoView({{block:'center'}})")
    page.wait_for_timeout(250)


def _now(page):
    return page.get_attribute(RAIL, "aria-valuenow")


def test_rail_is_an_accessible_progressbar():
    page, _ = open_page("main", reduced_motion=True)
    assert page.get_attribute(RAIL, "aria-valuemin") == "1"
    assert page.get_attribute(RAIL, "aria-valuemax") == "4"
    assert _now(page) == "1"
    assert page.get_attribute(RAIL, "aria-label")


def test_controls_hidden_on_hero_visible_in_tour():
    page, _ = open_page("main", reduced_motion=True)
    assert not page.locator(BAR).is_visible()
    _into_tour(page)
    assert page.locator(BAR).is_visible()


def test_next_advances_progress():
    page, _ = open_page("main", reduced_motion=True)
    _into_tour(page)
    assert page.get_attribute('[data-beat="partnership"]', "data-active") is not None
    page.click(NEXT)
    page.wait_for_timeout(250)
    assert _now(page) == "2"
    assert page.get_attribute('[data-beat="operations"]', "data-active") is not None
    assert page.get_attribute('[data-beat="partnership"]', "data-active") is None


def test_next_by_keyboard():
    page, _ = open_page("main", reduced_motion=True)
    _into_tour(page)
    page.focus(NEXT)
    page.keyboard.press("Enter")
    page.wait_for_timeout(250)
    assert _now(page) == "2"


def test_next_label_names_the_next_stop():
    page, _ = open_page("main", reduced_motion=True)
    _into_tour(page)
    assert page.inner_text(NEXT).strip().startswith("Next: Operations")
    page.click(NEXT)
    page.wait_for_timeout(250)
    assert page.inner_text(NEXT).strip().startswith("Next: Brand system")


def test_last_beat_label_is_contact_and_leads_to_the_end():
    page, _ = open_page("main", reduced_motion=True)
    _into_tour(page)
    for _ in range(3):
        page.click(NEXT)
        page.wait_for_timeout(250)
    assert _now(page) == "4"
    assert page.inner_text(NEXT).strip() == "Contact"
    page.click(NEXT)
    page.wait_for_timeout(300)
    top = page.evaluate("document.querySelector('.tour-end').getBoundingClientRect().top")
    assert top < 700
    assert not page.locator(BAR).is_visible()


def test_active_beat_follows_scrolling():
    page, _ = open_page("main", reduced_motion=True)
    _into_tour(page, "brand")
    assert _now(page) == "3"
    assert page.get_attribute('[data-beat="brand"]', "data-active") is not None


def _first_duration(page, selector):
    value = page.eval_on_selector(selector, "e => getComputedStyle(e).transitionDuration")
    return float(value.split(",")[0].strip().rstrip("s"))


def test_reduced_motion_has_no_transitions():
    page, _ = open_page("main", reduced_motion=True)
    assert _first_duration(page, ".tour-beat") == 0
    assert _first_duration(page, ".tour-rail-fill") == 0


def test_motion_transitions_exist_when_allowed():
    page, _ = open_page("main", reduced_motion=False)
    assert _first_duration(page, ".tour-beat .tour-visual") > 0
    assert _first_duration(page, ".tour-rail-fill") > 0


def test_no_scroll_hijack():
    src = (REPO / "tour.js").read_text()
    for token in ("wheel", "touchmove", "preventDefault"):
        assert token not in src, token


def test_javascript_off_has_no_next_button():
    page, _ = open_page("main", javascript=False)
    assert page.locator(NEXT).count() == 0
    assert page.locator(BAR).count() == 0


def test_no_console_errors_while_touring():
    page, errors = open_page("main", reduced_motion=True)
    _into_tour(page)
    page.click(NEXT)
    page.wait_for_timeout(200)
    assert errors == []
