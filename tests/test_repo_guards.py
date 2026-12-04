"""Repo-level guards that need no browser."""
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

import pytest

REPO = Path(__file__).resolve().parent.parent
SITES = {name: root for name, root in {"main": REPO, "portfolio": REPO / "portfolio"}.items()
         if (root / "index.html").exists()}


class _Scan(HTMLParser):
    def __init__(self):
        super().__init__()
        self.inline_script = False
        self.inline_style_tag = False
        self.style_attrs = 0
        self.refs = []
        self._in_script = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "style" in a:
            self.style_attrs += 1
        if tag == "script":
            if a.get("src"):
                self.refs.append(a["src"])
            else:
                self._in_script = True
        if tag == "style":
            self.inline_style_tag = True
        if tag == "link" and a.get("href"):
            self.refs.append(a["href"])
        if tag in ("img", "source", "video", "audio", "iframe") and a.get("src"):
            self.refs.append(a["src"])
        if tag == "a" and a.get("href"):
            self.refs.append(a["href"])
        if tag in ("img", "source") and a.get("srcset"):
            self.refs.extend(p.strip().split()[0] for p in a["srcset"].split(",") if p.strip())

    def handle_data(self, data):
        if self._in_script and data.strip():
            self.inline_script = True

    def handle_endtag(self, tag):
        if tag == "script":
            self._in_script = False


def _scan(site):
    p = _Scan()
    p.feed((SITES[site] / "index.html").read_text(encoding="utf-8"))
    return p


def test_vercelignore_excludes_non_site_dirs():
    lines = {l.strip() for l in (REPO / ".vercelignore").read_text().splitlines()}
    for entry in ("portfolio/", "docs/", "tests/", "scripts/", "shared/"):
        assert entry in lines, f"{entry} missing from .vercelignore"


def test_preview_checks_is_gitignored():
    assert "preview-checks/" in (REPO / ".gitignore").read_text().splitlines()


@pytest.mark.parametrize("site", sorted(SITES))
def test_no_inline_script_or_style(site):
    p = _scan(site)
    assert not p.inline_script, "inline <script> body found"
    assert not p.inline_style_tag, "inline <style> found"
    assert p.style_attrs == 0, f"{p.style_attrs} style= attributes found"


@pytest.mark.parametrize("site", sorted(SITES))
def test_local_references_resolve(site):
    root = SITES[site]
    missing = []
    for ref in _scan(site).refs:
        u = urlparse(ref)
        if u.scheme or u.netloc or ref.startswith(("#", "mailto:", "tel:", "data:")):
            continue
        path = u.path.lstrip("/") if u.path.startswith("/") else u.path
        if path and not (root / path).exists():
            missing.append(ref)
    assert not missing, missing
