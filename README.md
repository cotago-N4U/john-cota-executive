# John Cota — executive site and portfolio

Two static sites in one repository. No build step: plain HTML, CSS and vanilla JavaScript.

| Site | Folder | Vercel project |
|---|---|---|
| cotago.co | repository root | `john-cota-executive` |
| portfolio.cotago.co | `portfolio/` | `john-cota-private-review` (its root directory is not yet set to `portfolio`) |

The root site's `.vercelignore` keeps `portfolio/`, `tests/`, `docs/` and working files out of its deploy.

## Branches

- `main` is what is live today.
- `claude/redesign-2026-12` is the redesign: new palette grown from the logo, a guided tour on the home page, a creative portrait, rebuilt exhibits, the universal résumé, and the portfolio brought into this repository with the same treatment.

## Preview locally

```bash
python3 -m http.server 4173            # cotago.co
python3 -m http.server 4174 --directory portfolio   # portfolio.cotago.co
```

## Tests

Python, pytest and Playwright (headless Chrome). From the repository root:

```bash
python3 -m pytest tests -q
```

The suite serves each site with its own `vercel.json` headers, so the portfolio's content-security policy is enforced. Screenshots from the cross-site sweep land in `preview-checks/` (not committed).

## Rules the sites follow

- No inline scripts, inline styles or `style=` attributes; JavaScript sets styles through the CSS object model only.
- Every page is complete with scripting off, with reduced motion, and with web fonts blocked.
- New copy is listed in `docs/superpowers/specs/new-copy.md`.

## Before any launch

Push, the portfolio's Vercel root directory, preview links and the merge to `main` are each separate decisions. See `docs/superpowers/plans/2026-12-03-site-redesign.md`, Task 15.
