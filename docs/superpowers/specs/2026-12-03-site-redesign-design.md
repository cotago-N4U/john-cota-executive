# cotago.co + portfolio.cotago.co redesign: design

Date: 2026-12-03. Branch: `claude/redesign-2026-12` (from production commit `de7deb2`). Status: awaiting John's approval. Nothing is built or deployed.

## Intent

John Cota is job-searching for Senior Director-level brand, creative and marketing roles. The main visitors are **recruiters and hiring managers**. Both sites must show his creative and marketing ability through their own design, and must make it obvious in seconds where to go next. He wants them to look more creative than today (in the spirit of cotaform.com, but distinct), with bolder colors and a guided, animated route through his experience.

## Goals

1. A guided journey on cotago.co: one clear primary action per screen, a visible sense of progress, and a "next" step always in reach.
2. New brand colors grown from the cota-go logo, replacing the pale lime-yellow and coral.
3. cota-go favicon and mark used across both sites.
4. Portrait presented in a distinctive shape rather than a plain rectangle.
5. "Community, observed," "Made by hand," and "One language. Many expressions." redesigned as deliberate exhibits, not add-ons.
6. Portfolio redesigned: fewer things competing, strongest work shown large, same palette and mark as the main site.
7. The universal résumé replaces the current public PDF.
8. Portfolio source lives in the same GitHub repo.

## Non-goals

- No Cal.com or booking widget (John's decision).
- No new claims, metrics or case-study evidence. Existing evidence boundaries stay: client artwork is labeled as original studies or excerpts; department results stay attributed to others; the Medicare concept pilot stays labeled as a prototype.
- No changes to cotaform.com.
- No analytics, forms or third-party scripts.

## Anti-goals (a failure even if it "works")

- A page that looks impressive but makes a recruiter hunt for the résumé, the case studies or the contact.
- Scroll-jacking, motion that cannot be turned off, or anything unreadable on a phone.
- Anything that reads as cotaform.com cloned, or as an "AI profile" instead of an executive site.

## Constraints found

- Production cotago.co deploys from branch `codex/ai-practice-2026-11-18`, not `main`. This work branches from that commit.
- The portfolio's current source is a separate uploaded snapshot, not in GitHub. Its working copy is `~/Documents/ChatGPT/CAREER/CotaGo Revision/Portfolio` on John's computer. It is read from, never written to.
- The portfolio's Vercel config sets a strict Content-Security-Policy: scripts, styles, images and media from `'self'` only (plus Google Fonts), no inline scripts, no outside connections. Any animation code must be self-hosted and in external files.
- If portfolio code moves into this repo as `/portfolio`, the main site's `.vercelignore` must exclude `portfolio/` and `docs/`, or they would be served at cotago.co/portfolio and cotago.co/docs.
- ChatGPT/Codex is editing the same working folder in parallel (identity.css, galleries.js, résumé swap, favicon). This is a competing version, not a base. John compares the two and picks one; the two are not merged.
- Vercel project settings (the portfolio project's root directory and Git connection) change only after John confirms again at that step.
- No push to GitHub and no production deploy without John's explicit approval. Preview deployments sit behind his Vercel login.
- Portfolio assets include two MP4s (about 11 MB and 19 MB). Fine for GitHub without LFS.

## Approaches considered

- **A. One scroll-driven story.** Most "propelled" feel; requires rebuilding scene navigation; highest accessibility and phone risk.
- **B. Keep the scenes, add guidance.** Smallest change; keeps deep links and accessibility work; least dramatic.
- **C. Hybrid (chosen; John liked B and C and left the pick to Claude).** A short scroll-driven tour on the home page that ends in one action and leads into the three case studies, which stay as separate scenes. Animation where first impressions form, depth preserved where recruiters read.

## Decisions

John decided: audience is recruiters and hiring managers; no Cal.com; palette grows from the logo; portfolio code goes into the same repo; approach C.

### Calls made by Claude (marked so John can overrule)

1. **Palette.** Logo colors measured from the supplied file: cyan `#25AAE1`, charcoal `#3A3A3C`, gray `#6D6E71`. Proposed tokens: ink `#0E1016`, electric cyan `#1FB5FF` (the logo cyan, lifted), ultraviolet `#6A3DFF`, signal pink `#FF3D8B`, paper `#F4F6FA`. Dark ink for the tour and hero; paper for long reading sections. Contrast checked for all text pairings before build.
2. **Type.** Keep Bricolage Grotesque, Manrope and DM Mono (already loaded, already allowed by the CSP). Change scale, weight and layout instead.
3. **Home journey (C).** One hero with a single button. Then a pinned, scroll-driven tour with a progress rail and a persistent "Next" control, in the existing order: Community, Operations, Brand system, Method. Each beat has one sentence, one visual and one link into its case study. It ends on contact: email, LinkedIn and résumé. Navigation reduced to four items: Work, Practice, Portfolio, Résumé. Tour order is also reachable by keyboard and works with scripting off (plain sections in order).
4. **Photo.** Keep the approved portrait unaltered. Place it inside the logo's ring-and-circle shape with a cyan ring. Background removal only if John asks.
5. **Three exhibits.** "Community, observed" as a draggable contact sheet; "Made by hand" as a studio wall with hover details for title, medium and year; "One language. Many expressions." as a flip-through of the brand guide excerpts. All keep the existing captions and labels.
6. **Shared design file.** One tokens-and-components stylesheet used by both sites.
7. **Portfolio structure.** Short hero; four featured projects shown large, each with a one-line description already on the site (Community Resource Center identity, L.A. Care Covered brand, Medicare integrated campaign, Graphic Design Workflow); the rest in the filterable archive; then the Medicare concept pilot with video; then contact. The four featured picks are Claude's choice.
8. **Copy.** Existing copy stays. New connective lines (tour transitions, hero button) are written in John's direct, plain voice and listed for his review.
9. **Résumé.** The universal résumé is served at the existing path `/assets/John-Cota-Executive-Resume.pdf` so current links keep working.
10. **Motion.** CSS and small self-hosted JavaScript. No framework. `prefers-reduced-motion` turns animation off. No wheel or touch interception.
11. **Favicon.** `favicon.ico` plus PNG sizes from the supplied logo files.
12. **Leftover.** The portfolio `package.json` lists `@vercel/functions` on a static site; remove it.

## Verification

Playwright checks at 1440, 1024, 768, 390 and 320 px: no horizontal overflow, keyboard path through the tour, deep links, back/forward, reduced motion, scripting off, CSP console errors, filter and lightbox on the portfolio. Contrast checks on every color pairing. Screenshots reviewed by eye. Preview URLs on Vercel for John.

## Delivery

1. Build on `claude/redesign-2026-12`, portfolio under `/portfolio`.
2. John reviews previews next to ChatGPT's version.
3. John picks. Then, with his confirmation: push, merge, point the portfolio Vercel project at `/portfolio`, deploy.

## Left to the builder

Exact motion timing and easing, spacing and type scale, image sizes and formats, copy for the tour transitions (within the voice above), and how the portfolio's featured block degrades on narrow screens.
