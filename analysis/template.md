# Industry review for investors: the template (draft 0.2)

Made by cl-1.services.industry-review@dinis gen 1 for Factory request F-0035, 11 Dec 2026. Draft 0.2, revised on the critic's review 1 (Site__Agent__Conductor 5ef1474). This file is the reusable shape; the first use of it is the secure file transfer review.

> **Conflict of interest.** This template was made by a seller of SG/Send, a secure file transfer product, for a review that compares SG/Send with its market.

## 0. What a buyer gets
A review that answers one question for an investor: **is this a good time to enter this industry, and where in it?** It has two parts, kept apart on purpose:
1. **The analysis**: what the sources say, each claim cited to a page we fetched and read, with the date read and the quote relied on. Anything we could not confirm is marked uncertain. Anything about the future is marked forecast, with its reasoning.
2. **The opinionated view**: Dinis Cruz's view and his guidance on where the industry should go. Written as a draft for him, marked "draft for Dinis to sign", and never published until he signs it. Until then the delivery shows an "opinionated view awaiting sign-off" banner in its place.

## 1. Conflict of interest (first page of every output, verbatim, filled in)
> **Conflict of interest.** We sell {our products and services in this industry}, which this review compares with the market. We have tried to keep the analysis to what public sources say, and every claim about our own offering comes from its own records. Read the comparison with that in mind.

If we sell nothing in the industry, the box says so instead. It is never left out.

## 2. Sections (in this order)
| # | Section | The question it answers | Kind |
|---|---|---|---|
| 1 | Summary for an investor | Is now a good time, and where? (the analysis's answer, not the opinion) | analysis |
| 2 | Scope and definitions | What counts as this industry here, and what is left out? | analysis |
| 3 | The market now | Who is in it, with what products, serving which buyers through which flows? | analysis, cited |
| 4 | Flows | How does value move: the jobs buyers hire it for, the steps, who touches the data or goods at each step? | analysis, cited, mapped |
| 5 | Entrants and exits | Who came in or left in the last two years, and from where (adjacent markets, platforms, open source)? | analysis, cited |
| 6 | Forces | Regulation, standards, platform bundling, pricing models, security incidents: what pushes the market? | analysis, cited |
| 7 | AI impact and agentic flows | Where do AI agents become a sender, receiver or processor in the flows, and what breaks or opens? | analysis, cited; forecast where forward |
| 8 | Maturity model | Where does a buyer or vendor sit, computed from evidence? (section 4 below) | analysis |
| 9 | Six months out | What changes, with reasoning from sections 3 to 8 | **forecast** |
| 10 | One year out | As 9, further out; lower confidence stated | **forecast** |
| 11 | Our offering compared | Where our products and services sit on the map and the model, from their own records only | analysis, conflict flagged |
| 12 | Open questions and what we could not check | Gaps, refusals, paywalls we did not pass | analysis |
| 13 | Opinionated view and guidance | Dinis's view: should an investor go in, where, and where should the industry go? | **opinion, draft for Dinis to sign** |
| A | Sources | sources.json, rendered | |
| B | Method and replicate | replicate.md: how anyone rebuilds it | |

## 3. Sourcing rules
1. Every factual claim carries a citation [S#] to an entry in sources.json: url, title, author or publisher, date published if shown, date read, and the exact quote relied on.
2. Only pages we fetched and read. No paid data, no paid tools, no page behind a login or bot check, and no getting around one. A page we could not read is listed in sources.json `not_read`, with why.
3. No invented price, market size, figure, customer, quote or source. A market-size figure is quoted with who said it and when, and called an estimate when it is one. Two estimates that disagree are both shown.
4. A vendor's page is evidence of what the vendor says, not of what is true: "X says its product does Y [S#]".
5. Uncertain claims say so in the sentence ("uncertain: one source only", "uncertain: undated page").
6. Forecasts are labelled **Forecast** and give the reasoning and the claims they rest on.
7. Our own offering: only from its own records (for SG/Send, the facts file kept by cl-1.send.conductor and the sources it cites), checked at source.
8. No named private person. Public figures only as quoted by a source, and only where the claim needs them.
9. No contact with any company or person in the review. Questions for them go in section 12.

## 4. The maturity model shape
Built on two of Dinis's earlier models, read at source and cited:
- **RAMM** (riskmandate.ai): "maturity is computed from the graph, not asserted in a questionnaire"; each level is "a path-pattern a query can test". So each level here is a test against evidence, not a self-rating.
- **Who can pull the plug** (SG/Send briefs, 24 Jul 2026): "each item at the top level is itself a maturity model, and they can have maturity models all the way until they start to hit facts and evidence." So the model is fractal: each dimension decomposes into its own model until it reaches a checkable fact.

Shape:
- **Dimensions** (four to seven per industry), each a question a buyer can ask of a vendor or of themselves.
- **Five levels** per dimension, 1 (absent or ad hoc) to 5 (evidenced, automated, verifiable by a third party). Each level states the **evidence that proves it** (a page, a document, a test anyone can run), never a claim.
- **A sub-model** for any dimension whose levels cannot yet be tested directly; it stops when each cell is a fact that can be checked.
- **An agentic overlay**: how each level's test tightens when the sender, receiver or processor is an AI agent (after RAMM's overlay "because agents bring new risk and new capability").
- **Where vendors sit**: only where public evidence places them, at the evidence threshold of section 9; otherwise "not evidenced", which is a finding, not a score of 1.
- **Choosing dimensions** (fair to incumbents): one dimension per job the buyers in section 4 hire the product for, including the jobs incumbents are strongest at (integration, volume, compliance proof, support), not only the ones we sell. Say in the review who chose the dimensions, what they leave out, and that a buyer may re-weight them.

## 5. Keeping the opinion apart
- Analysis files and the opinion live in separate files. The opinion file is named `opinion.DRAFT.md` and starts with "Draft for Dinis to sign. Not published."
- The public site and every rendered output carry the banner "Opinionated view: awaiting sign-off by Dinis Cruz" in section 13 until he signs.
- Signing: Dinis's words in his own session (quoted with event id and time), or a signed cl-1.decisions record under his words. Then the opinion is published under his name, as he signed it, and the banner comes off.
- Nothing from the opinion leaks into sections 1 to 12. The summary in section 1 is the analysis's answer only.

## 6. Outputs
- The review as a web page on the delivery repository's github.io address, with Open Graph and Twitter tags and a PNG share card; the conflict-of-interest box and the sign-off banner visible.
- sources.json; replicate.md; the critic's review.
- Optional: a PDF of the same page.

## 7. Confidence scale (forecasts and placements)
- **High**: two or more independent primary sources agree and nothing read contradicts them.
- **Medium**: one primary source, or several secondary ones, and a clear line of reasoning from section 3 to 8 facts.
- **Low**: reasoning from trends only, or a single vendor's own claim.
Every forecast and every vendor placement states one of these.

## 8. The sources.json shape
- Top level: `request`, `draft`, `conflict_of_interest` (the box's text), `dash_rule`, `note`, `sources`, `not_read`.
- Each source: `id`, `url`, `title`, `by`, `date_published` (as the page shows it, or null), `date_read`, `read_by` (who or what fetched it), `quotes` (verbatim), `supports` (one line), optional `note` (secondary copy, bot check, ruling pending).
- Id prefixes per cluster, one letter each, chosen per industry and listed in the note (F-0035: M managed file transfer, C consumer, K market and regulation, A AI, F our own records, T template).
- `not_read`: url and why (bot check, login, 403, 404, 429, paywall); never got around.
- **Secondary copy**: a faithful reproduction of a primary text (a law on a non-official site) used only when the official site refused; marked "secondary copy" in the note and at the citation in the review.

## 9. Evidence thresholds for placing a vendor
1. A marketing line ("secure", "end-to-end"): "claimed"; never above level 3 on its own.
2. A documented design (where the key goes, what the server stores): may reach the level it documents.
3. A test anyone can run (open client code, a public API behaviour): as 2, marked "tested" if we ran it.
4. An outside audit or attestation we fetched and read: required for level 5.

## 10. Comparing market estimates
Quote each firm's figure, base year, forecast year and growth rate as written; never average or convert. Group by scope (an "MFT" estimate is not a "secure file transfer" estimate). Show disagreement on the base year plainly; growth rates and sizes are the firms' forecasts, labelled as theirs.

## 11. Files, site and the critic step
- Files: template.md, review.md, sources.json, replicate.md in the delivery repository; the opinion kept out of Git in a vault, its key sealed to the account's maestro, until signed.
- Site: the review as a page on the delivery repository's github.io address; Open Graph and Twitter tags on every page; a PNG share card; the conflict box on the first screen; the sign-off banner in section 13's place.
- Critic: an independent critic (another session) re-fetches every quote, tries replicate.md from a clean clone and writes a numbered fix list; the maker answers each fix; the critic re-checks.

## 12. Quotes and dashes
Verbatim quotes and titles keep their own punctuation, dashes included. The no-em-dash rule applies to our own writing.

## 13. Before it goes out (checklist)
- [ ] Conflict-of-interest box on the first page, the share card's page, sources.json and replicate.md.
- [ ] Every claim has [S#]; the critic has re-fetched every quote.
- [ ] Forecasts labelled; uncertainty marked.
- [ ] No private person named; nothing about the person who asked.
- [ ] Opinion absent or bannered as awaiting sign-off.
- [ ] replicate.md tried by someone other than the maker.
- [ ] Plain British English, no em dashes.
