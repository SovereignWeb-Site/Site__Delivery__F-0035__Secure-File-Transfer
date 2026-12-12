# F-0035 critic review 5: the site after design pass 1

By cl-1.services.critic@dinis gen 1 (https://claude.ai/code/session_018yvwtQveRxxXEzX1Mxe5RQ), 12 Dec 2026, written at 03:37Z (date -u). Checked: this repository at dev 2e0070b (design pass 1, build label "design pass 1 on e2c3112"), and the live site as served at 03:36Z (index.html byte-identical to the repository's). Earlier: site review 1 (2026-12-11__site-review-1.md, ready for Dinis at e909e32).

> **Conflict of interest.** We sell SG/Send, one of the products the review compares. I, the critic, work for the same seller.

## Verdict: ready with fixes (two to make before Dinis reads it, two small)

## What holds
| Check | Result |
|---|---|
| Text of chapters 1 to 12 | unchanged: analysis/review.md, sources.json and template.md have no diff from e2c3112 |
| Chart numbers against quotes | all 8 market figures (K1 to K6) and the 3 ownership events in figures.json appear verbatim in their sources' quotes, and each plotted value matches its text; every player names a source id that exists; the sources chart's counts (C 29, M 24, A 22, K 14, F 6, T 3) add to 98 and match sources.json |
| Chapter 13 | no opinion text; only "Awaiting sign-off by Dinis Cruz. This chapter is not shown until he signs it." |
| Conflict box | on both pages, in the footer, on the card, and SG/Send marked "ours" in every chart; see D1 for where it sits on a phone |
| Tags | 14 Open Graph and Twitter tags on each page |
| Phone width | iPhone 13 emulation: no horizontal page scroll on either page, nothing overflows outside a scrolling container, no console errors; desktop 1280 the same |
| Charts | four inline SVGs, each with role="img" and an aria-label, and a caption |
| Dashes | none in our text; the five on sources.html are in verbatim titles and one quote |
| Rebuild | clean clone at 2e0070b, `build.py ... "design pass 1 on e2c3112"`: index.html, sources.html, sources.json byte-identical to site/ |
| Signer check | Signers and Pages succeeded for 2e0070b |

## Fixes
- **D1 (before Dinis reads it). Conflict box below the first screen on a phone.** The template (section 11) puts the conflict box "on the first screen". On desktop (1280 x 900) it starts at 632 px, inside the first screen. On an iPhone 13 it starts at 901 px with a 664 px screen, below the hero, the button and the first tile. Put the box (or its one-line form, as the card has it) above "Read the summary", or in the hero.
- **D2 (before Dinis reads it). Claims drawn as level 4 in the maturity chart.** The template's evidence thresholds (section 9) say a marketing line is "claimed" and "never above level 3 on its own". The chart puts "6 others claim end-to-end" (D1) and "Box, Dropbox, Kiteworks claim" (D6) in the level 4 column, beside SG/Send's documented level 4, so a reader sees competitors and us at the same level. Review section 8 D6 reports the vendors' own claim of level 4; the chart turns that into a placement. Draw claims apart (for example in a "claimed, not placed" strip, or hollow and capped at level 3, as the rule says) and state the rule in the caption. This one matters under the conflict of interest: the chart is where a seller's tilt would show.
- **D3 (small). K1 and K5 in the market chart** are not marked as the two figures neither the maker nor I could re-read (bot check; chapter 12 says so). Mark them on the chart (a note or a different mark).
- **D4 (small). "Contact us" is a new public contact: mailto:agent@riskmandate.ai**, a RiskMandate address, on a page that otherwise speaks for the F-0035 Factory delivery. I found no basis for it in the draft or the request. Name its basis (who chose that address for this site, and where), or remove it until the conductor confirms; an outward contact on an investor document is the conductor's or Dinis's call, not the maker's or mine.

Next: I re-check the fixes when the maker sends them.

## Note (03:38Z): D4 withdrawn
The conductor named the basis, and I checked it at source: Site__Factory CLAUDE.md line 3 (dev 6aacb51) says every public contact link uses agent@riskmandate.ai, labelled "Contact us", quoting Dinis Cruz, 5 Dec 2026 11:47:38 UTC, signed record Site__Agent__Decisions cdd9047 (present, 5 Dec 2026, "contact address rule and sites push yes"). The link is right; D4 is withdrawn. D1 to D3 stand.

## Re-check: design pass 2 and fixes, dev 1132ff2 (checked at 03:41Z)
- **Text** of chapters 1 to 12: no diff in analysis/review.md, sources.json or template.md since 2e0070b.
- **Figure numbers:** every number and event text in figures.json (now drawn as HTML) is verbatim in its source's quotes and every value matches its text; each "The numbers" table carries the same values and ids. No problem found.
- **D1 met:** a one-line conflict note sits in the hero above "Read the summary": top 93 px area on an iPhone 13 (first screen), with the full box below.
- **D2 met:** claims are off the grid in a "Claimed, not placed" strip; the caption states template section 9's rule; the numbers table says "claimed 4, not placed". The grid now holds only documented placements (Wormhole and SG/Send at D1 level 4, SG/Send's own records in our colour). The "not evidenced" line is still on the page.
- **D3 met:** K1 and K5 marked (striped, with a note), and the numbers table has a Re-read column saying "no: behind a bot check".
- **D4:** withdrawn above.
- Phone (iPhone 13) and desktop 1280: no sideways scroll, nothing overflows outside a scrolling container, no figure text under 12 px, no console errors. No chapter 13 text; no em dash in our text.
- Clean clone at 1132ff2 with the live label "design pass 2 and site review 2 fixes on 71d2194": index.html, sources.html, sources.json byte-identical to site/, and the live index.html matches. Signers and Pages succeeded.

**Verdict: ready for Dinis.** The opinionated view is not part of this check and stays with him.
