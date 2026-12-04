from pathlib import Path

from conftest import SITE_ROOTS, open_page

P = SITE_ROOTS["portfolio"]


def _html():
    return (P / "index.html").read_text(encoding="utf-8")


def test_baseline_is_pre_chatgpt():
    html = _html()
    assert "identity.css" not in html
    assert "go-header" not in html


def test_package_json_absent():
    assert not (P / "package.json").exists()


def test_loads_without_console_errors():
    page, errors = open_page("portfolio")
    assert errors == []


def test_archive_card_count_is_13():
    page, _ = open_page("portfolio")
    assert page.locator("[data-category]").count() == 13


def test_filters_toggle():
    page, _ = open_page("portfolio")
    total = page.locator("[data-category]").count()
    page.click('[data-filter="operations"]')
    visible = page.locator("[data-category]:not([hidden])")
    assert 0 < visible.count() < total
    cats = {visible.nth(i).get_attribute("data-category") for i in range(visible.count())}
    assert cats == {"operations"}
    page.click('[data-filter="all"]')
    assert page.locator("[data-category]:not([hidden])").count() == total


def test_lightbox_opens():
    page, _ = open_page("portfolio")
    page.locator(".image-button").first.click()
    assert page.locator("dialog.lightbox[open]").count() == 1
