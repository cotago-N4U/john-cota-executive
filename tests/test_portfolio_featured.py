from conftest import SITE_ROOTS, open_page

P = SITE_ROOTS["portfolio"]
TITLES = ["Community Resource Center joint identity", "L.A. Care Covered product brand",
          "Medicare Plus integrated campaign", "Graphic Design Workflow"]
FEATURED = "#featured .featured-project"


def _open(width=1440, height=900, javascript=True):
    page, errors = open_page("portfolio", "/", width, height, reduced_motion=True, javascript=javascript)
    page.wait_for_timeout(200)
    return page, errors


def test_four_featured_projects():
    page, errors = _open()
    assert page.locator(FEATURED).count() == 4
    titles = [t.strip() for t in page.locator(f"{FEATURED} h3").all_text_contents()]
    assert titles == TITLES
    assert errors == []


def test_featured_images_have_alt_and_open_lightbox():
    page, _ = _open()
    buttons = page.locator(f"{FEATURED} .image-button")
    assert buttons.count() == 3
    for i in range(3):
        button = buttons.nth(i)
        alt = button.locator("img").get_attribute("alt")
        assert (alt or "").strip()
        button.scroll_into_view_if_needed()
        button.click()
        assert page.eval_on_selector(".lightbox", "d => d.open")
        assert page.get_attribute(".lightbox img", "alt") == button.get_attribute("data-alt")
        assert page.get_attribute(".lightbox img", "src").endswith(button.get_attribute("data-image"))
        page.click(".lightbox-close")
        assert not page.eval_on_selector(".lightbox", "d => d.open")


def test_archive_still_has_all_13_cards():
    page, _ = _open()
    assert page.locator("[data-category]").count() == 13
    assert page.locator("#samples .sample-card").count() == 13
    assert page.locator("#featured [data-category]").count() == 0


def test_featured_precedes_archive():
    page, _ = _open()
    order = page.evaluate("""() => {
      const f = document.querySelector('#featured'), s = document.querySelector('#samples');
      return f.compareDocumentPosition(s) & Node.DOCUMENT_POSITION_FOLLOWING ? 'featured-first' : 'archive-first';
    }""")
    assert order == "featured-first"


def test_workflow_feature_links_to_the_workflow():
    page, _ = _open()
    link = page.locator(f"{FEATURED}:nth-of-type(4) a.featured-link")
    assert link.get_attribute("href") == "#graphic-workflow-title"
    assert page.locator("#graphic-workflow-title").count() == 1


def test_current_pilot_section_kept():
    page, _ = _open()
    assert page.locator("#current").count() == 1
    sources = page.eval_on_selector_all("#current video source", "els => els.map(e => e.getAttribute('src'))")
    assert sources == ["assets/dsnp/Six-Degrees-of-Diz_Sample-Reel.mp4",
                       "assets/dsnp/A-Dramatic-Reading_Sample-Reel.mp4"]
    text = " ".join(page.locator("#current").text_content().split())
    assert "Prototype disclosure" in text
    assert "The talent is an AI stand-in—not Diz" in text
    assert "no campaign results claimed" in text


def test_hero_is_headline_and_one_paragraph():
    page, _ = _open()
    assert page.locator(".hero h1").count() == 1
    assert page.locator(".hero p:not(.eyebrow)").count() == 1


def test_no_overflow_at_320():
    page, errors = _open(width=320, height=700)
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    assert errors == []
