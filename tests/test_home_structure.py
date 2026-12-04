import pytest

from conftest import open_page

BEATS = ["partnership", "operations", "brand", "practice"]


def _visible_scene_ids(page):
    return page.evaluate("[...document.querySelectorAll('.scene')].filter(s => !s.hidden && s.offsetParent !== null).map(s => s.id)")


def test_one_primary_action_in_first_viewport():
    page, _ = open_page("main", "/", 1440, 900)
    ctas = page.locator(".primary-cta")
    assert ctas.count() == 1
    box = ctas.first.bounding_box()
    assert ctas.first.is_visible() and box["y"] + box["height"] <= 900
    assert page.locator("#start-tour").get_attribute("href") == "#tour"
    assert page.locator("#start-tour").get_attribute("class") == "primary-cta"


def test_nav_has_four_items():
    page, _ = open_page("main")
    links = page.locator(".nav-links a")
    assert links.count() == 4
    texts = [t.replace("↗", "").replace("(PDF)", "").strip() for t in links.all_inner_texts()]
    assert texts == ["Work", "Practice", "Portfolio", "Résumé"]
    hrefs = [links.nth(i).get_attribute("href") for i in range(4)]
    assert hrefs[:3] == ["#work", "#practice", "https://portfolio.cotago.co"]
    assert hrefs[3].endswith("John-Cota-Executive-Resume.pdf")


def test_tour_beats_in_order():
    page, _ = open_page("main")
    assert page.locator("section#tour.tour").count() == 1
    order = page.eval_on_selector_all("#tour article.tour-beat", "els => els.map(e => e.dataset.beat)")
    assert order == BEATS


def test_every_beat_link_target_exists():
    page, _ = open_page("main")
    for beat in BEATS:
        link = page.locator(f'#tour article[data-beat="{beat}"] a.beat-link')
        assert link.count() == 1, beat
        assert link.get_attribute("href") == f"#{beat}"
        assert page.locator(f"section.scene#{beat}").count() == 1


def test_each_beat_has_one_sentence_and_one_visual():
    page, _ = open_page("main")
    for beat in BEATS:
        art = page.locator(f'#tour article[data-beat="{beat}"] .tile-art')
        assert art.count() == 1, beat
        assert page.locator(f'#tour article[data-beat="{beat}"] .tour-sentence').count() == 1, beat


def test_tour_end_has_contact_paths():
    page, _ = open_page("main")
    end = page.locator("#tour .tour-end")
    assert end.locator('a[href^="mailto:john@cotago.co"]').count() == 1
    assert end.locator('a[href*="linkedin.com/in/johncota-go"]').count() == 1
    assert end.locator('a[href$="John-Cota-Executive-Resume.pdf"]').count() == 1
    assert end.locator('a[href="#about"]').count() == 1


def test_ai_scene_reachable_from_practice_beat():
    page, _ = open_page("main")
    assert page.locator('#tour article[data-beat="practice"] a[href="#ai"]').count() == 1


def test_scripting_off_shows_all_beats():
    page, _ = open_page("main", javascript=False)
    for beat in BEATS:
        assert page.locator(f'#tour article[data-beat="{beat}"]').is_visible(), beat
    assert page.locator(".tour-end").is_visible()


@pytest.mark.parametrize("scene", ["operations", "brand", "ai", "practice", "about", "partnership"])
def test_deep_links(scene):
    page, errors = open_page("main", f"/#{scene}")
    assert _visible_scene_ids(page) == [scene]
    assert errors == []


def test_unknown_hash_falls_back_to_home():
    page, _ = open_page("main", "/#nonsense")
    assert _visible_scene_ids(page) == ["work"]


def test_tour_hash_loads_home_with_tour_in_view():
    page, _ = open_page("main", "/#tour", reduced_motion=True)
    assert _visible_scene_ids(page) == ["work"]
    top = page.evaluate("document.getElementById('tour').getBoundingClientRect().top")
    assert -5 <= top < 200


def test_start_button_scrolls_to_tour_without_changing_scene():
    page, _ = open_page("main", "/", reduced_motion=True)
    page.click("#start-tour")
    page.wait_for_timeout(200)
    top = page.evaluate("document.getElementById('tour').getBoundingClientRect().top")
    assert -5 <= top < 200
    assert _visible_scene_ids(page) == ["work"]


def test_back_returns_to_home():
    page, _ = open_page("main", "/", reduced_motion=True)
    page.click('#tour a.beat-link[href="#operations"]')
    assert _visible_scene_ids(page) == ["operations"]
    page.go_back()
    assert _visible_scene_ids(page) == ["work"]
