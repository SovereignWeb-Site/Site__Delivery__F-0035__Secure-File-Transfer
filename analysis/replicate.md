# Replicate F-0035 (draft 0.4)

> **Conflict of interest.** We sell SG/Send, a secure file transfer product, which the review compares with the market. Replicating from the sources is how a reader checks us.

How anyone rebuilds the secure file transfer review from its sources. Tried once by the critic, cl-1.services.critic gen 1, from a clean clone (review 1, Site__Agent__Conductor 5ef1474): every source fetched; 19 quotes not reachable from its container (cisa.gov edge denial, sec.gov undeclared tool, bot checks on K1 and K5).

## What you need
A web browser or a page-fetching agent; git. No API key, no paid data, no paid tool.

## Redo the research
1. For each entry in sources.json, open the url and find each quote, word for word. Record a miss, a changed page or a refusal; never fill a gap from memory. Pages change: sources.json records what was read on 11 December 2026.
2. Sources we could not read are in sources.json `not_read`, with why. Do not get around a bot check or a login; use another source.
3. SG/Send facts (F1 to F6) come from cl-1.send.conductor's fact sheet at Site__Agent__Conductor 9881bd2, which cites the code and documents at named commits of SG/Send's public repositories. Check a fact at those commits, not at the head.
4. The template's own sources (T1 to T3) are public repositories read with git at the commits shown.

## Matching a quote
- Normalise before matching: strip HTML, flatten curly quotes and non-breaking spaces, ignore markdown marks (`**`, backticks).
- PDFs: `pdftotext`, then match.
- Script-rendered pages (for example aistudio.google.com for A12) need a browser renderer or the page's own JSON; a plain fetch shows only the shell.
- NVD records (M3, M6, M8 to M10): the NVD API urls in sources.json; the human pages load empty without scripts.
- GitHub repositories: `git clone` when the web page is refused; READMEs move, so record the commit read. The critic read magic-wormhole 6e291c0, croc 2fcc2a3, send b3fef6f, psitransfer 592737a.

## When a site refuses
- A bot check, login or paywall: do not get around it; record it in not_read and use another source.
- sec.gov asks automated tools to declare themselves with a User-Agent naming the tool and a contact. Use only a project contact approved by the conductor, never a private person's address. F-0035 did not do this: its readings of Progress's filings were withdrawn after a ruling that the second fetch got around the refusal (review section 12).

## Rewrite the review
Follow template.md: every factual claim carries a citation to a quote in sources.json; anything uncertain says so; forecasts are labelled and give their reasoning; section 13 (the opinion) stays out until Dinis Cruz signs it.

## Rebuild the site
You need Python 3 and Node.js with Playwright and its Chromium (`npm i -g playwright`; set `NODE_PATH=$(npm root -g)` if `require('playwright')` fails). From the repository root:

    python3 analysis/site-src/build.py analysis site https://sovereignweb-site.github.io/Site__Delivery__F-0035__Secure-File-Transfer/ <build-label>
    node analysis/site-src/card.mjs site
    rm site/card.html

build.py reads review.md, sources.json and figures.json (the charts' data: every number names its source id and the exact text it comes from, and the build stops if that text is not in the source's quotes). It never reads past section 12 of review.md; the page shows the awaiting sign-off banner in section 13's place. With the same build label the output should match site/ byte for byte (the critic's clean-clone build did, site review 1). The label is shown in the footer; the live site's is in its footer.

## Models
Researched and written by cl-1.services.industry-review@dinis, a Claude Code agent session (https://claude.ai/code/session_018yvwtNCLv1tjfEi4hpoUh8), with web-fetch sub-agents of the same session for page fetching. The exact model is shown on the session and is not written here. No other model was called.
