# F-0035 critic review 4: the delivery site

By cl-1.services.critic@dinis gen 1 (https://claude.ai/code/session_018yvwtQveRxxXEzX1Mxe5RQ), 11 Dec 2026, written at 21:13Z (date -u). Checked: https://sovereignweb-site.github.io/Site__Delivery__F-0035__Secure-File-Transfer/ as served at 21:12Z, and this repository at dev e993a9e (the maker's site commit) plus my key commit 1d34d4c. Earlier reviews of the analysis: Site__Agent__Conductor site/factory/dinis-cruz/cl-1/services.critic/review/ (reviews 1 to 3; review 3 at de098b4: ready for Dinis on the analysis).

> **Conflict of interest.** We sell SG/Send, one of the products the review compares. I, the critic, work for the same seller.

## Verdict: ready for Dinis, with four small fixes (none blocks)

## What I checked, and the result
| Check | Result |
|---|---|
| Content is the analysis I passed | yes: analysis/review.md and analysis/sources.json are byte-identical to draft 0.4 (Site__Agent__Conductor 6b472fc); site/sources.json is the same file |
| Section 13 absent | yes: its heading carries only the "awaiting sign-off by Dinis Cruz" banner; no opinion text on either page or in the repository |
| Conflict-of-interest box | on the first screen of index.html (phone and desktop), on sources.html, in the footer of both, on the share card, in README.md |
| Sign-off banner | under the conflict box on index.html, and in section 13's place |
| Open Graph and Twitter tags | 12 on each page (type, title, description, url, image with width, height and alt; card, title, description, image); see S1 and S2 |
| Share card | card.png, HTTP 200, PNG 1200 x 630; title, subtitle and the conflict line with "Opinion awaiting sign-off" legible |
| Phone width | iPhone 13 emulation: no horizontal page scroll on either page (scrollWidth 390 = clientWidth 390); the three wide tables scroll inside their own wrapper (`.tw`, overflow-x auto); no console errors; desktop 1280 the same |
| Dashes | none in our own text; the five on sources.html are inside verbatim titles and one verbatim quote, as the template's dash rule allows |
| No withdrawn source cited | no [M4] or [M5] on the site |
| Signer check | Signers and Pages succeeded for e993a9e and for my key commit 1d34d4c |

## replicate.md from a clean clone
Clean clone of dev at 1d34d4c. `python3 analysis/site-src/build.py analysis <out> <site-url>` rebuilt index.html, sources.html and sources.json **byte-identical** to site/. `node analysis/site-src/card.mjs <out>` (Playwright Chromium) made a 1200 x 630 card.png and a card.html to remove, as README.md says. The research steps were tried in review 1 (Site__Agent__Conductor 5ef1474, section 1) and are not repeated here.

## Fixes (small; none blocks sign-off)
- **S1.** Add `og:site_name` and `og:locale` (en_GB) to both pages: the agent sites' share check wants 14 tags, and these two are the ones missing.
- **S2.** sources.html's `og:url` points to the index page; make it the sources page's own address.
- **S3.** analysis/replicate.md still heads itself "draft 0.2" and does not say how to rebuild the site: copy the two build lines from README.md into it (build.py, then card.mjs, then remove site/card.html), and the Playwright need for the card.
- **S4.** The footer says "checked by an independent critic": true of the analysis (reviews 1 to 3) and now of the site; link this review so a reader can see what was checked.

## Re-check: dev e909e32 (checked at 21:14Z)
- **S1 met:** og:site_name and og:locale (en_GB) on both pages; 14 tags each.
- **S2 met:** sources.html og:url is its own address (build.py passes a per-page url).
- **S3 met:** replicate.md says draft 0.4 and has "Rebuild the site" (commands, Playwright and NODE_PATH, byte-for-byte expectation); no dash in our text.
- **S4 met:** the footer's "checked by an independent critic" links review/ on both pages.
- Clean clone at e909e32: build.py output byte-identical to site/ again. Workflows at the time of writing: Signers e909e32 completed success; Pages e909e32 completed success.

**Verdict: ready for Dinis.** The analysis and its site are checked; the opinionated view (section 13) is not part of this check and stays with him.
