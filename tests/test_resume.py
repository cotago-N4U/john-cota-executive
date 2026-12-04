import hashlib

from conftest import REPO, open_page, server_url

# sha256 of /mnt/user-data/uploads/b8dcc290-John_Cota_Universal_Resume.pdf (the file John supplied)
SUPPLIED_SHA256 = "b8543795a527a0a90ea7fd259609a24525fcfb7b0b73f69357bbc4fa0b286ca8"


def test_resume_matches_supplied_file():
    served = (REPO / "assets" / "John-Cota-Executive-Resume.pdf").read_bytes()
    assert hashlib.sha256(served).hexdigest() == SUPPLIED_SHA256


def test_resume_link_serves_pdf():
    page, _ = open_page("main")
    link = page.locator('a[href$="John-Cota-Executive-Resume.pdf"]').first
    href = link.get_attribute("href")
    resp = page.request.get(server_url("main") + "/" + href)
    assert resp.status == 200
    assert resp.headers["content-type"] == "application/pdf"
