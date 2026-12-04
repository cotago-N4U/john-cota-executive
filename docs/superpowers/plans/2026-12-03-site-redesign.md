# cotago.co + portfolio.cotago.co redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Redesign both sites with a logo-derived palette, a guided home-page tour, a ring-framed portrait, three redesigned exhibits, a restructured portfolio, and the universal résumé.

**Architecture:** Plain HTML/CSS/vanilla JS, no framework, no build step. Repo root is the main site; `/portfolio` is the portfolio site (second Vercel project, root directory `portfolio`). One source stylesheet `shared/brand.css` is copied into both sites by `scripts/sync-shared.sh`. Tests are pytest + Playwright (Python) driving `/usr/bin/google-chrome` against a local static server that applies each site's `vercel.json` headers.

**Tech Stack:** HTML, CSS, JS (classic scripts, self-hosted only), Python 3 + pytest + Playwright, git.

**Spec:** `docs/superpowers/specs/2026-12-03-site-redesign-design.md` (approved by John, 2026-12-03). Work on branch `claude/redesign-2026-12`.

## Global Constraints

- Audience is recruiters and hiring managers. No Cal.com, no booking widget, no analytics, no forms, no third-party scripts.
- No new claims or metrics. Keep every existing caption, evidence label and attribution. New connective copy is listed in `docs/superpowers/specs/new-copy.md` for John's review (create it in Task 6, append in later tasks).
- Tokens (exact): ink `#0E1016`, electric cyan `#1FB5FF`, ultraviolet `#6A3DFF`, signal pink `#FF3D8B`, paper `#F4F6FA`; logo cyan `#25AAE1`, logo charcoal `#3A3A3C`, logo gray `#6D6E71`.
- Legacy hex values must not remain: `#ff6845`, `#ff684d`, `#edf2a1`, `#e8f29c`, `#c73b1b`, `#775106`, `#772718`.
- Fonts stay Bricolage Grotesque, Manrope, DM Mono (Google Fonts).
- Portfolio CSP (in `portfolio/vercel.json`) stays: scripts, styles, images, media from `'self'` only. No inline `<script>`, `<style>`, or `style=""` attributes on either site. JS may set styles through the CSSOM (`el.style.setProperty`).
- Portraits in `assets/portraits/` are not modified. Portrait alt texts stay verbatim.
- `prefers-reduced-motion` disables all animation; no wheel, touchmove or scroll interception; everything works with scripting off.
- Résumé is served at `assets/John-Cota-Executive-Resume.pdf`.
- Never push, never touch Vercel settings, never deploy. Local commits go on the working branch only, after John OKs commits (asked at handoff). Every commit message ends with these two lines: `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>` and `Claude-Session: https://claude.ai/code/session_01NV5VBpm62c3zGhBqCZj7sj`.
- Never write to `~/Documents/ChatGPT/CAREER/CotaGo Revision` (read-only source).

## Review Focus

1. Deep link or reload on `/#operations`, `/#brand`, `/#ai`, `/#unknown`, then browser Back: expect the right scene, or the home tour for an unknown hash (Task 6, 7).
2. Scripting disabled: expect all content readable in order, no empty gaps or dead buttons (Task 6, 9, 10, 11).
3. Reduced motion and keyboard-only use: expect no animation and a visible focus ring on every interactive element (Task 7, 14).
4. 320 px wide and 200% text zoom: expect no horizontal scroll, no clipped headings (Task 14).
5. Google Fonts blocked or slow: expect fallback fonts with no overflow or hidden text (Task 14).

---

### Task 1: Test harness and repo guards

**Files:**
- Create: `tests/conftest.py`, `tests/test_repo_guards.py`
- Modify: `.vercelignore`, `.gitignore`

**Interfaces:**
- Produces: `open_page(site: str, path: str = "/", width: int = 1440, height: int = 900, reduced_motion: bool = False, javascript: bool = True) -> tuple[Page, list[str]]` where `site` is `"main"` or `"portfolio"` and the list collects console errors; `SITE_ROOTS: dict[str, Path]`; `contrast(fg: str, bg: str) -> float` (WCAG ratio from two `#RRGGBB` strings).

- [ ] **Step 1: Write failing tests** in `tests/test_repo_guards.py`: `test_vercelignore_excludes_non_site_dirs` (main `.vercelignore` lists `portfolio/`, `docs/`, `tests/`, `scripts/`, `shared/`); `test_no_inline_script_or_style[site]`; `test_local_references_resolve[site]` (every relative `href`/`src` in each `index.html` exists on disk). Parametrize over sites whose root exists.
- [ ] **Step 2: Run** `python3 -m pytest tests -q`. Expected: FAIL on the ignore test (pytest and playwright come with `pip install --break-system-packages pytest playwright` if missing).
- [ ] **Step 3: Implement** `conftest.py`: a session-scoped threaded `http.server` per site that adds the headers from that root's `vercel.json`; Playwright launched with `executable_path="/usr/bin/google-chrome"`, `headless=True`. Add the ignore lines; add `preview-checks/` to `.gitignore`.
- [ ] **Step 4: Run** the same command. Expected: PASS.
- [ ] **Step 5: Commit** `test: add harness and repo guards`.

### Task 2: Import the portfolio baseline

**Files:**
- Create: `portfolio/**`, `tests/test_portfolio_baseline.py`
- Delete: `portfolio/package.json`

**Interfaces:**
- Produces: `portfolio/` as a clean copy of the pre-change portfolio (file layout: `index.html`, `styles.css`, `script.js`, `workflow.css`, `workflow.js`, `vercel.json`, `robots.txt`, `.vercelignore`, `assets/{brand,dsnp,identity,previews,samples}`).

- [ ] **Step 1: Write failing tests**: `test_baseline_is_pre_chatgpt` (`portfolio/index.html` contains neither `identity.css` nor `go-header`); `test_package_json_absent`; `test_loads_without_console_errors` (CSP applied); `test_filters_toggle` (clicking `[data-filter="operations"]`-style buttons hides non-matching `[data-category]` cards, "All" restores); `test_lightbox_opens` (clicking `.image-button` sets `dialog.lightbox[open]`); `test_archive_card_count_is_13`.
- [ ] **Step 2: Run**; expected FAIL (no `portfolio/`).
- [ ] **Step 3: Copy the source.** Use `device_stage_files` on `/Users/n4u-cota/Documents/ChatGPT/CAREER/CotaGo Revision/December 3 release/Portfolio before.zip`. Unzip into its own new empty directory with `python3 -I -m zipfile -e`, then copy into `portfolio/`. Do not use the live `Portfolio/` folder (it contains ChatGPT's edits). If the card count is not 13, record the real count in the test and tell John.
- [ ] **Step 4: Run** tests. Expected: PASS.
- [ ] **Step 5: Commit** `feat: import portfolio baseline into repo`.

### Task 3: Brand tokens, favicon, shared stylesheet

**Files:**
- Create: `shared/brand.css`, `scripts/sync-shared.sh`, `brand.css`, `portfolio/brand.css`, `assets/identity/{cota-go-240.png,cota-go-512.png,apple-touch-icon.png}` and the same three under `portfolio/assets/identity/`, `tests/test_brand.py`
- Modify: `index.html`, `portfolio/index.html` (`<head>`: `brand.css` link before the site stylesheet; icon links), `favicon.ico` (add to both site roots from the supplied file `/mnt/user-data/uploads/629dbc7d-favicon.ico`)

**Interfaces:**
- Produces: CSS custom properties `--ink --cyan --ultraviolet --pink --paper --logo-cyan --logo-charcoal --logo-gray`; `scripts/sync-shared.sh` copies `shared/brand.css` to both site roots.

- [ ] **Step 1: Write failing tests**: `test_brand_css_identical_in_three_places`; `test_tokens_match_spec` (the five spec hex values appear verbatim in `shared/brand.css`); `test_contrast_pairs` using `contrast()` with minimums: ink/paper 4.5, paper/ink 4.5, ink/cyan 4.5, paper/ultraviolet 4.5, ink/pink 4.5, pink/ink 4.5, ultraviolet/ink 3.0 (large display text only); `test_icon_links_resolve[site]` (`rel=icon` and `rel=apple-touch-icon` targets exist).
- [ ] **Step 2: Run**; expected FAIL.
- [ ] **Step 3: Implement** the stylesheet, the sync script, and icons (PNG sizes made from `/mnt/user-data/uploads/4ef613e0-image.png` with Pillow; 512 and 180 square, transparent kept).
- [ ] **Step 4: Run**; expected PASS.
- [ ] **Step 5: Commit** `feat: brand tokens, favicon and shared stylesheet`.

### Task 4: Universal résumé

**Files:**
- Modify: `assets/John-Cota-Executive-Resume.pdf`
- Create: `tests/test_resume.py`

- [ ] **Step 1: Write failing tests**: `test_resume_matches_supplied_file` (sha256 of the served file equals the sha256 of `/mnt/user-data/uploads/b8dcc290-John_Cota_Universal_Resume.pdf`, computed with `sha256sum` and pasted as a constant); `test_resume_link_serves_pdf` (header nav `Résumé` link resolves to HTTP 200, `application/pdf`).
- [ ] **Step 2: Run**; expected FAIL on hash.
- [ ] **Step 3: Replace** the file.
- [ ] **Step 4: Run**; expected PASS.
- [ ] **Step 5: Commit** `content: replace public résumé with universal résumé`.

### Task 5: Main-site palette

**Files:**
- Modify: `styles.css`, `ai.css`, `workflow.css`, `index.html` (stylesheet link order only)
- Create: `tests/test_main_palette.py`

**Interfaces:**
- Consumes: Task 3 tokens.

- [ ] **Step 1: Write failing tests**: `test_no_legacy_hex` over `index.html`, `*.css`, `*.js` at repo root; `test_scene_contrast[scene]` for `work, partnership, operations, brand, practice, ai, about` (open `/#<scene>`; computed colour of the scene `h1` against the effective background ≥ 3.0, first `p` ≥ 4.5).
- [ ] **Step 2: Run**; expected FAIL.
- [ ] **Step 3: Replace** coral, lime and pastel scene colours with tokens: dark ink hero and tour surfaces, paper reading sections, cyan/ultraviolet/pink accents. Case-scene backgrounds: partnership pink-on-ink, operations ultraviolet, brand cyan.
- [ ] **Step 4: Run**; expected PASS. Look at screenshots of all seven scenes with Read.
- [ ] **Step 5: Commit** `style: logo-derived palette on main site`.

### Task 6: Home structure — single action, four-item nav, tour markup (no motion)

**Files:**
- Modify: `index.html` (`#work` scene, header nav), `styles.css`
- Create: `tests/test_home_structure.py`, `docs/superpowers/specs/new-copy.md`

**Interfaces:**
- Produces (DOM contract for Task 7): `a#start-tour.primary-cta[href="#tour"]` (the only `.primary-cta` in the hero); `section#tour.tour` containing four `article.tour-beat[data-beat]` in order `partnership, operations, brand, practice`, each with one sentence, one visual, and `a.beat-link[href="#<beat>"]`; `div.tour-end` containing `a[href^="mailto:john@cotago.co"]`, the LinkedIn link, the résumé link, and `a[href="#about"]`. Nav `.nav-links` has exactly four links: Work (`#work`), Practice (`#practice`), Portfolio (`https://portfolio.cotago.co`), Résumé. Scenes `#about` and `#ai` remain, reachable from `.tour-end` and the practice beat.

- [ ] **Step 1: Write failing tests**: `test_one_primary_action_in_first_viewport` (1440×900: exactly one visible `.primary-cta`); `test_nav_has_four_items`; `test_tour_beats_in_order`; `test_every_beat_link_target_exists`; `test_scripting_off_shows_all_beats` (`javascript=False`, four beats visible); `test_deep_links[hash]` for `#operations #brand #ai #practice #about` (exactly one visible `.scene`, correct id) and `#nonsense` (falls back to `#work`); `test_back_returns_to_home`.
- [ ] **Step 2: Run**; expected FAIL.
- [ ] **Step 3: Restructure** the home markup; reuse existing case-study sentences and artwork for beats; write only the hero button label and beat transitions as new copy and log them in `new-copy.md`.
- [ ] **Step 4: Run**; expected PASS.
- [ ] **Step 5: Commit** `feat: single-action home and tour markup`.

### Task 7: Tour behavior

**Files:**
- Create: `tour.js`, `tour.css`, `tests/test_tour.py`
- Modify: `index.html` (`<script src="tour.js" defer>`)

**Interfaces:**
- Consumes: Task 6 DOM contract.
- Produces: `function initTour(root: HTMLElement): void`; a progress rail `[role=progressbar][aria-valuemin=1][aria-valuemax=4][aria-valuenow]`; `button.tour-next` whose text reads `Next: <beat name>`, and `Contact` on the last beat; `data-active` on the in-view beat.

- [ ] **Step 1: Write failing tests**: `test_next_advances_progress` (click `.tour-next`: `aria-valuenow` 1→2 and `data-active` moves); `test_next_by_keyboard`; `test_last_beat_label_is_contact`; `test_reduced_motion_has_no_transitions` (computed `transition-duration` is `0s` on beats and rail); `test_no_scroll_hijack` (`tour.js` source contains none of `wheel`, `touchmove`, `preventDefault`); `test_javascript_off_hides_next_button`.
- [ ] **Step 2: Run**; expected FAIL.
- [ ] **Step 3: Implement** with `IntersectionObserver` for active beat and `scrollIntoView` for Next (`behavior` follows the reduced-motion media query). Beat reveal and rail fill use CSS transitions only.
- [ ] **Step 4: Run**; expected PASS.
- [ ] **Step 5: Commit** `feat: scroll tour with progress rail and next control`.

### Task 8: Portrait in the ring

**Files:**
- Modify: `index.html` (wrap `.hero-portrait` and `.contact-portrait` in `.portrait-frame` with `span.portrait-ring[aria-hidden=true]`), `styles.css`
- Create: `tests/test_portrait.py`

- [ ] **Step 1: Write failing tests**: `test_portrait_assets_unchanged` (`git diff --name-only de7deb2 -- assets/portraits` is empty); `test_portrait_alt_text_verbatim` (hero: `John Cota smiling against a softly blurred background`; about: `John Cota in a front-facing portrait with a softly blurred background`); `test_ring_present_hero_and_about`; `test_no_overflow_at_320`.
- [ ] **Step 2: Run**; expected FAIL.
- [ ] **Step 3: Implement** the cyan ring and circular mask in CSS only; image elements untouched.
- [ ] **Step 4: Run**; expected PASS; view hero and about screenshots.
- [ ] **Step 5: Commit** `style: portrait inside logo ring`.

### Task 9: Exhibit — Community, observed (`.photo-essay`)

**Files:**
- Create: `exhibits.css`, `exhibits.js`, `tests/test_exhibit_community.py`
- Modify: `index.html`

**Interfaces:**
- Produces: `function initContactSheet(root: HTMLElement): void` in `exhibits.js` (Tasks 10 and 11 add their init functions to the same file).

- [ ] **Step 1: Write failing tests**: `test_thirteen_frames_with_alt_and_caption`; `test_captions_verbatim` (Connection, Movement, Place, Encounter, Craft, Rhythm, Stillness, Expression, Detail, Presence, Together, Attention, Character); `test_arrow_keys_move_focus`; `test_drag_scrolls_track` (pointer drag changes `scrollLeft`); `test_javascript_off_is_a_grid`.
- [ ] **Step 2: Run**; expected FAIL.
- [ ] **Step 3: Implement** a horizontal scroll-snap contact sheet with pointer-event drag; fallback grid without scripting.
- [ ] **Step 4: Run**; expected PASS.
- [ ] **Step 5: Commit** `feat: community observed contact sheet`.

### Task 10: Exhibit — Made by hand (`.handmade`)

**Files:**
- Modify: `exhibits.js`, `exhibits.css`, `index.html`
- Create: `tests/test_exhibit_handmade.py`

**Interfaces:**
- Produces: `function initStudioWall(root: HTMLElement): void`.

- [ ] **Step 1: Write failing tests**: `test_five_works_with_exact_metadata` (Us Kids, oil on canvas, 1998; Half Real, acrylic on canvas, 1993; Shaker, pen on paper, 1996; Grace & Vero, acrylic on canvas, 1994; Her & Her, gouache on paper, 1997); `test_details_visible_on_focus_without_hover`; `test_closing_line_kept` (Photography, Painting, Leadership line unchanged); `test_javascript_off_shows_all_details`.
- [ ] **Step 2: Run**; expected FAIL.
- [ ] **Step 3: Implement** the studio-wall layout; title, medium and year reveal on hover and focus-within.
- [ ] **Step 4: Run**; expected PASS.
- [ ] **Step 5: Commit** `feat: made by hand studio wall`.

### Task 11: Exhibit — One language. Many expressions. (`.brand-artifacts`)

**Files:**
- Modify: `exhibits.js`, `exhibits.css`, `index.html`
- Create: `tests/test_exhibit_brandguide.py`

**Interfaces:**
- Produces: `function initFlipThrough(root: HTMLElement): void`.

- [ ] **Step 1: Write failing tests**: `test_five_steps_in_order` (Foundation, Architecture, Partnership, Expression, Application); `test_step_buttons_use_aria_pressed`; `test_arrow_keys_change_step`; `test_javascript_off_lists_all_steps`; `test_excerpt_labels_kept` (existing source-note text unchanged).
- [ ] **Step 2: Run**; expected FAIL.
- [ ] **Step 3: Implement** a flip-through of the existing excerpt images, with real `<img>` elements and buttons.
- [ ] **Step 4: Run**; expected PASS.
- [ ] **Step 5: Commit** `feat: brand guide flip-through`.

### Task 12: Portfolio palette, header and mark

**Files:**
- Modify: `portfolio/index.html`, `portfolio/styles.css`
- Create: `tests/test_portfolio_palette.py`

- [ ] **Step 1: Write failing tests**: `test_no_legacy_hex_portfolio` (also forbid `#ebe7df`, `#1646dd`, `#5a214e`, `#e7b3d2`); `test_header_has_mark_and_four_links` (Selected samples, Current work, Contact, cotago.co ↗); `test_portfolio_contrast` (hero `h1`, body `p`, card text); re-run all Task 2 baseline tests.
- [ ] **Step 2: Run**; expected FAIL.
- [ ] **Step 3: Apply** tokens, ink hero, paper cards, the cota-go mark in the header.
- [ ] **Step 4: Run**; expected PASS.
- [ ] **Step 5: Commit** `style: portfolio palette and header`.

### Task 13: Portfolio featured block

**Files:**
- Modify: `portfolio/index.html`, `portfolio/styles.css`
- Create: `tests/test_portfolio_featured.py`

- [ ] **Step 1: Write failing tests**: `test_four_featured_projects` (`#featured .featured-project` count 4, titles: Community Resource Center joint identity; L.A. Care Covered product brand; Medicare Plus integrated campaign; Graphic Design Workflow); `test_featured_images_have_alt_and_open_lightbox`; `test_archive_still_has_all_13_cards`; `test_featured_precedes_archive`; `test_current_pilot_section_kept` (`#current`, both MP4 links, prototype disclosure text).
- [ ] **Step 2: Run**; expected FAIL.
- [ ] **Step 3: Implement** a large-format featured block reusing existing preview images and descriptions; no new claims. Shorten the hero to the headline and one paragraph.
- [ ] **Step 4: Run**; expected PASS.
- [ ] **Step 5: Commit** `feat: portfolio featured projects`.

### Task 14: Cross-site sweep

**Files:**
- Create: `tests/test_sweep.py`

- [ ] **Step 1: Write the sweep**: for each site and width in 1440, 1024, 768, 390, 320: `test_no_horizontal_overflow`, `test_no_console_errors`, screenshots to `preview-checks/`. Also `test_reduced_motion_has_no_running_animations` (`document.getAnimations()` empty), `test_fonts_blocked_still_readable` (block `fonts.googleapis.com` and `fonts.gstatic.com`; no overflow), `test_text_zoom_200_no_overflow`, `test_focus_ring_visible` (Tab through every link and button on each site; each focused element has a non-`none` outline or box-shadow).
- [ ] **Step 2: Run** `python3 -m pytest tests -q`. Expected: all pass; fix any failure at its source task's files.
- [ ] **Step 3: Review** every screenshot with Read; list visual defects and fix them.
- [ ] **Step 4: Commit** `test: cross-site sweep`.

### Task 15: Release gate (requires John)

- [ ] **Step 1:** Update `README.md` with the branch layout and the two-site structure; run the full test suite.
- [ ] **Step 2:** Send John `git diff --stat`, `new-copy.md`, and screenshots. Stop.
- [ ] **Step 3:** Only after John says yes to each, separately: (a) push `claude/redesign-2026-12`; (b) set the `john-cota-private-review` Vercel project root directory to `portfolio`; (c) share preview URLs; (d) merge and promote. Do not run any of these without a fresh yes.
