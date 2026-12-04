"""Test harness: static servers that apply each site's vercel.json headers,
plus a Playwright helper. Chrome is /usr/bin/google-chrome (headless)."""
import atexit
import json
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
SITE_ROOTS = {"main": REPO, "portfolio": REPO / "portfolio"}
FONT_HOSTS = ("fonts.googleapis.com", "fonts.gstatic.com")

_servers = {}
_pw = None
_browser = None
_contexts = []


def _headers_for(root: Path):
    cfg = root / "vercel.json"
    if not cfg.exists():
        return []
    out = []
    for rule in json.loads(cfg.read_text()).get("headers", []):
        if rule.get("source") in ("/(.*)", "/:path*", "/(.*)/"):
            out += [(h["key"], h["value"]) for h in rule["headers"]]
    return out


def _handler(root: Path):
    extra = _headers_for(root)

    class Handler(SimpleHTTPRequestHandler):
        def end_headers(self):
            for k, v in extra:
                self.send_header(k, v)
            super().end_headers()

        def log_message(self, *a):
            pass

    return partial(Handler, directory=str(root))


class _QuietServer(ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address):  # browsers abort media streams; not an error
        pass


def server_url(site: str) -> str:
    if site not in _servers:
        root = SITE_ROOTS[site]
        srv = _QuietServer(("127.0.0.1", 0), _handler(root))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        _servers[site] = srv
    return f"http://127.0.0.1:{_servers[site].server_address[1]}"


def _get_browser():
    global _pw, _browser
    if _browser is None:
        from playwright.sync_api import sync_playwright
        _pw = sync_playwright().start()
        _browser = _pw.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True)
    return _browser


def open_page(site, path="/", width=1440, height=900, reduced_motion=False, javascript=True,
              block_fonts=True):
    """Open `site` ("main"|"portfolio") at `path`; return (page, console_errors).
    Google Fonts requests are answered empty (the sandbox has no network), so
    pages render with fallback fonts and font fetches never count as errors."""
    ctx = _get_browser().new_context(
        viewport={"width": width, "height": height},
        reduced_motion="reduce" if reduced_motion else "no-preference",
        java_script_enabled=javascript,
    )
    _contexts.append(ctx)
    if block_fonts:
        for host in FONT_HOSTS:
            ctx.route(f"https://{host}/**", lambda r: r.fulfill(status=200, body="", content_type="text/css"))
    page = ctx.new_page()
    errors = []
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(server_url(site) + path, wait_until="load")
    return page, errors


def _lum(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    chans = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        chans.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * chans[0] + 0.7152 * chans[1] + 0.0722 * chans[2]


def contrast(fg: str, bg: str) -> float:
    a, b = sorted((_lum(fg), _lum(bg)), reverse=True)
    return (a + 0.05) / (b + 0.05)


@pytest.fixture(autouse=True)
def _close_contexts():
    yield
    while _contexts:
        try:
            _contexts.pop().close()
        except Exception:
            pass


def _shutdown():
    for srv in _servers.values():
        srv.shutdown()
    try:
        if _browser:
            _browser.close()
        if _pw:
            _pw.stop()
    except Exception:
        pass


atexit.register(_shutdown)


JS_EFFECTIVE = """
(sel) => {
  const parse = c => { const m = c.match(/rgba?\\(([^)]+)\\)/); const p = m[1].split(',').map(Number); return {r:p[0],g:p[1],b:p[2],a:p.length>3?p[3]:1}; };
  const el = document.querySelector(sel);
  if (!el) return null;
  let bg = null, n = el;
  while (n) { const c = parse(getComputedStyle(n).backgroundColor); if (c.a > 0.95) { bg = c; break; } n = n.parentElement; }
  if (!bg) bg = {r:255,g:255,b:255};
  const fg = parse(getComputedStyle(el).color);
  return {fg:[fg.r,fg.g,fg.b], bg:[bg.r,bg.g,bg.b]};
}
"""


def hex_of(rgb):
    return "#%02X%02X%02X" % tuple(int(round(v)) for v in rgb)
