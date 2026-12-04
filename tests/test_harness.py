from conftest import contrast, open_page, server_url
import urllib.request


def test_contrast_known_values():
    assert round(contrast("#000000", "#FFFFFF"), 1) == 21.0
    assert round(contrast("#FFFFFF", "#FFFFFF"), 1) == 1.0


def test_main_site_loads_with_vercel_headers_and_no_console_errors():
    page, errors = open_page("main")
    assert page.title()
    assert errors == []
    with urllib.request.urlopen(server_url("main") + "/") as r:
        assert r.headers["X-Content-Type-Options"] == "nosniff"
