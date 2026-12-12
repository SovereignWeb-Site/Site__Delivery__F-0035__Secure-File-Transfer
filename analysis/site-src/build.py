#!/usr/bin/env python3
"""Build the F-0035 delivery site from analysis/review.md, sources.json and figures.json.

Usage (from the repository root):
    python3 analysis/site-src/build.py analysis site <site-url> [<commit>]
then:
    node analysis/site-src/card.mjs site && rm site/card.html

Design: cl-1.design pass 1 (Site__Agent__Design d7f4863), the shared Factory delivery pattern.
Rules kept: the conflict-of-interest box on every page; the awaiting sign-off banner; section 13
(the opinion) is never read from review.md: the contents list marks it "awaiting sign-off" and the
page shows only its heading and a placeholder line. Infographics are HTML and CSS drawn from figures.json
(design pass 2, Site__Agent__Design 84b1a78: they reflow on a phone and each has a table of its numbers);
every number in them is checked against its source quote, or the build stops.
"""
import html, json, re, sys
from pathlib import Path

E = lambda s: html.escape(str(s), quote=True)
TITLE = "Secure file transfer: an industry review for investors"
SHORT = "F-0035 · Secure file transfer"
DESC = ("Who is in the secure file transfer market, how it moves, what AI agents change, "
        "and a maturity model to place vendors on. Every claim sourced. "
        "Conflict of interest: we sell SG/Send, which it compares.")
REPO = "https://github.com/SovereignWeb-Site/Site__Delivery__F-0035__Secure-File-Transfer"
CONTACT = "agent@riskmandate.ai"
COI = ("<strong>Conflict of interest.</strong> We sell SG/Send, a secure file transfer product, and services "
       "around it, which this review compares with the market. We have kept the analysis to what public "
       "sources say, and every claim about SG/Send comes from its own records. Read the comparison with that in mind.")
BANNER = ("<strong>Awaiting sign-off.</strong> Shown marked as a draft, and shared only once it is signed off. "
          "The opinionated view (chapter 13) is not shown until Dinis Cruz signs it.")
NAV = [("result", "Result"), ("request", "Request"), ("how", "How it was made"), ("team", "Team"),
       ("time-cost", "Time and cost"), ("checks", "Checks"), ("make-again", "Make it again"), ("sign-off", "Sign-off")]


def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


# ---------- markdown (the small subset review.md uses) ----------
def expand_ids(inner):
    ids = []
    for part in inner.split(","):
        part = part.strip()
        m = re.match(r"^([A-Z])(\d+) to ([A-Z])?(\d+)", part)
        if m:
            ids += [m.group(1) + str(i) for i in range(int(m.group(2)), int(m.group(4)) + 1)]
        else:
            m = re.match(r"^([A-Z]\d+)", part)
            if m:
                ids.append(m.group(1))
    return ids


def cite_html(inner, known, chapter, cited):
    ids = [i for i in expand_ids(inner) if i in known]
    for i in ids:
        cited.setdefault(i, [])
        if chapter and chapter not in cited[i]:
            cited[i].append(chapter)
    if not ids:
        return "[" + inner + "]"
    anchors = "".join(f'<span id="c-{chapter}-{i}"></span>' for i in ids)
    cls = "cite long" if len(inner) > 18 else "cite"
    return f'{anchors}<a class="{cls}" href="sources.html#{ids[0]}">[{inner}]</a>'


def inline(t, known, chapter, cited):
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\[([A-Z]\d+[^\]]*)\]", lambda m: cite_html(m.group(1), known, chapter, cited), t)
    return t


def md_to_html(md, known, chapter, cited):
    out, lines, i = [], md.split("\n"), 0
    il = lambda s: inline(s, known, chapter, cited)
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1; continue
        if ln.startswith("#"):
            n = len(ln) - len(ln.lstrip("#"))
            text = ln[n:].strip()
            out.append(f'<h{n} id="{chapter}-{slug(text)}">{il(text)}</h{n}>'); i += 1; continue
        if ln.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].startswith(">"):
                buf.append(lines[i][1:].strip()); i += 1
            out.append('<aside class="box">' + il(" ".join(buf)) + "</aside>"); continue
        if ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                if not re.match(r"^\|[\s\-|]+\|$", lines[i]):
                    rows.append([c.strip() for c in lines[i].strip("|").split("|")])
                i += 1
            head = "".join(f'<th scope="col">{il(c)}</th>' for c in rows[0])
            body = "".join("<tr>" + "".join(
                (f'<th scope="row">{il(c)}</th>' if k == 0 else f"<td>{il(c)}</td>") for k, c in enumerate(r)) + "</tr>"
                for r in rows[1:])
            label = E(re.sub(r"<[^>]+>", "", il(rows[0][0])) + " table")
            out.append(f'<div class="tw" tabindex="0" role="region" aria-label="{label}"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')
            continue
        if re.match(r"^(- |\d+\. )", ln):
            tag = "ol" if ln[0].isdigit() else "ul"
            items = []
            while i < len(lines) and re.match(r"^(- |\d+\. )", lines[i]):
                items.append(re.sub(r"^(- |\d+\. )", "", lines[i])); i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{il(x)}</li>" for x in items) + f"</{tag}>"); continue
        buf = []
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#|>|\||- |\d+\. )", lines[i]):
            buf.append(lines[i]); i += 1
        out.append("<p>" + il(" ".join(buf)) + "</p>")
    return "\n".join(out)


# ---------- figures (SVG from figures.json, numbers checked) ----------
def check_text(src, sid, text):
    if sid not in src or not any(text in q for q in src[sid]["quotes"]):
        sys.exit(f"figures.json: '{text}' is not in the quotes of {sid}")


def numbers(head, rows):
    th = "".join(f'<th scope="col">{E(h)}</th>' for h in head)
    tr = "".join("<tr>" + "".join((f'<th scope="row">{E(c)}</th>' if k == 0 else f"<td>{E(c)}</td>") for k, c in enumerate(r)) + "</tr>" for r in rows)
    return (f'<details class="nums"><summary>The numbers</summary><div class="tw" tabindex="0" role="region" aria-label="The numbers">'
            f'<table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div></details>')


def fig(fid, title, inner, caption, nums):
    return (f'<figure class="fig" id="{fid}" aria-labelledby="{fid}-t"><p class="figt" id="{fid}-t">{E(title)}</p>'
            f'{inner}<figcaption>{caption}</figcaption>{nums}</figure>')


def chart_sources(src_list):
    groups = [("C", "Consumer and end-to-end services"), ("M", "Managed file transfer"), ("A", "AI and agentic flows"),
              ("K", "Market size and regulation"), ("F", "SG/Send's own records"), ("T", "Template")]
    counts = [(n, sum(1 for s in src_list if s["id"][0] == p)) for p, n in groups]
    total, mx = sum(c for _, c in counts), max(c for _, c in counts)
    rows = "".join(f'<li class="row"><span class="rl">{E(n)}</span><span class="track"><span class="hbar{" ours" if n.startswith("SG") else ""}" style="width:{100 * c / mx:.1f}%"></span><span class="val">{c}</span></span></li>'
                   for n, c in counts)
    return total, f'<ul class="chart bars">{rows}</ul>', numbers(["Kind", "Sources"], [[n, c] for n, c in counts] + [["Total", total]])


def chart_market(m, src):
    pts = sorted(m["points"], key=lambda p: (p["year"], p["value"])) + [m["wider"]]
    for p in pts:
        check_text(src, p["id"], p["text"])
    vmax = 6.0
    rows = ""
    for p in pts:
        wider = p is m["wider"]
        nr = p.get("not_reread")
        label = f'{p["firm"]}, {p["year"]} [{p["id"]}]' + (" (wider scope)" if wider else "") + (" †" if nr else "")
        rows += (f'<li class="row"><span class="rl">{E(label)}</span><span class="track dots">'
                 f'<span class="stem" style="width:{100 * p["value"] / vmax:.1f}%"></span>'
                 f'<span class="dot{" hollow" if wider else ""}{" unver" if nr else ""}" style="left:{100 * p["value"] / vmax:.1f}%"></span>'
                 f'<span class="val" style="left:{100 * p["value"] / vmax:.1f}%">{E(p["value"])}</span></span></li>')
    ticks = "".join(f'<span style="left:{100 * v / vmax:.1f}%">{v}</span>' for v in range(0, 7))
    inner = f'<ul class="chart dotplot">{rows}<li class="row axis" aria-hidden="true"><span class="rl">{E(m["unit"])}</span><span class="track ticks">{ticks}</span></li></ul>'
    nums = numbers(["Firm", "Year", m["unit"], "Source", "Text quoted", "Re-read"],
                   [[p["firm"] + (" (wider scope)" if p is m["wider"] else ""), p["year"], p["value"], p["id"], p["text"], "no: " + m["not_reread_note"] if p.get("not_reread") else "yes"] for p in pts])
    return inner, nums


def chart_players(p, src):
    out, rows = [], []
    for g in p["groups"]:
        ours = g["name"].startswith("Ours")
        lis = ""
        for it in g["items"]:
            if it["id"] not in src:
                sys.exit(f"figures.json: unknown source {it['id']}")
            if it.get("event_text"):
                check_text(src, it["id"], it["event_text"])
            ev = f' <span class="ev">{E(it["event"])}</span>' if it.get("event") else ""
            lis += f'<li><a class="pl" href="sources.html#{E(it["id"])}">{E(it["name"])}</a>{ev}</li>'
            rows.append([g["name"], it["name"], it.get("event", ""), it["id"]])
        out.append(f'<div class="grp{" ours" if ours else ""}"><h4>{E(g["name"])}</h4><ul>{lis}</ul></div>')
    return f'<div class="players">{"".join(out)}</div>', numbers(["Group", "Vendor or service", "Ownership change", "Source"], rows)


def chart_maturity(m, src):
    dims = m["dimensions"]
    cells, rows = {}, []
    claimed = []
    for p in m["placements"]:
        if p["id"] not in src:
            sys.exit(f"figures.json: unknown source {p['id']}")
        who = p["who"].replace("|", " ")
        if p.get("claimed"):
            claimed.append(f'{E(dims[p["dim"] - 1].split(" ")[0])}: {E(who)} level {p["level"]} ({E(p["confidence"])})')
            rows.append([dims[p["dim"] - 1], f'claimed {p["level"]}, not placed', who, p["confidence"], p["id"]])
            continue
        cells.setdefault((p["dim"], p["level"]), []).append(
            f'<span class="{"oursT" if p.get("ours") else ""}">{E(who)} ({E(p["confidence"])})</span>')
        rows.append([dims[p["dim"] - 1], p["level"], who, p["confidence"], p["id"]])
    head = '<div class="mh"></div>' + "".join(f'<div class="mh">Level {lv}</div>' for lv in range(1, 6))
    grid = head + "".join(f'<div class="md">{E(d)}</div>' + "".join(f'<div class="mc">{"".join(cells.get((i + 1, lv), []))}</div>' for lv in range(1, 6))
                          for i, d in enumerate(dims))
    lst = "".join(f'<li><strong>{E(d)}</strong> ' + " ".join(f'Level {lv}: {"; ".join(cells[(i + 1, lv)])}.' for lv in range(1, 6) if (i + 1, lv) in cells) + "</li>"
                  for i, d in enumerate(dims) if any((i + 1, lv) in cells for lv in range(1, 6)))
    lst += f'<li>Not evidenced: {E(m["not_evidenced"])}</li>'
    strip = f'<p class="claimed"><strong>Claimed, not placed.</strong> {"; ".join(claimed)}.</p>'
    inner = f'<div class="mgrid">{grid}</div><ul class="mlist">{lst}</ul>{strip}'
    return inner, numbers(["Dimension", "Level", "Who", "Confidence", "Source"], rows)


# ---------- page ----------
CSS = """
:root{--bg:#fbfaf7;--fg:#1d1d1b;--mut:#55554f;--acc:#0b5d5b;--onacc:#ffffff;--box:#eef4f3;--ban:#f3efe2;--line:#d6d2c8;--bar:#0b5d5b;--ours:#8a5200;--card:#ffffff}
@media (prefers-color-scheme:dark){:root{--bg:#141413;--fg:#ecebe6;--mut:#b4b3ac;--acc:#7fd1cc;--onacc:#0f1f1e;--box:#1d2a29;--ban:#2c2a22;--line:#3c3b37;--bar:#5fb8b2;--ours:#f0b25a;--card:#1c1c1a}}
*{box-sizing:border-box}html{scroll-padding-top:104px}
body{margin:0;background:var(--bg);color:var(--fg);font:17px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
a{color:var(--acc)}a:focus-visible,[tabindex]:focus-visible{outline:3px solid var(--acc);outline-offset:2px}
.skip{position:absolute;left:-999px;top:0;background:var(--fg);color:var(--bg);padding:.6rem 1rem;z-index:20}.skip:focus{left:8px;top:8px}
header.top{position:sticky;top:0;z-index:10;background:var(--bg);border-bottom:1px solid var(--line)}
.bar{max-width:68rem;margin:0 auto;height:48px;display:flex;align-items:center;justify-content:space-between;padding:0 16px;gap:1rem}
.bar .id{font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pill{border:1px solid var(--line);background:var(--ban);border-radius:999px;padding:.1rem .7rem;font-size:.85rem;white-space:nowrap}
.navw{position:relative;max-width:68rem;margin:0 auto}.navw::after{content:"";position:absolute;top:0;right:0;bottom:0;width:3rem;pointer-events:none;background:linear-gradient(90deg,transparent,var(--bg))}@media (min-width:900px){.navw::after{display:none}}
nav.sec{overflow-x:auto;white-space:nowrap;padding:0 2.5rem 0 16px}
nav.sec a{display:inline-block;padding:.6rem .6rem;min-height:44px;text-decoration:none;color:var(--fg);font-size:.95rem}
nav.sec a[aria-current]{text-decoration:underline;text-underline-offset:6px}
.frame{max-width:68rem;margin:0 auto;padding:0 16px}
.hero{padding:2rem 0 .5rem}.hero h1{font-size:clamp(2rem,6vw,3.2rem);line-height:1.15;margin:.4rem 0 .6rem;font-weight:650}
.coi1{max-width:42rem;margin:.4rem 0;padding:.4rem .7rem;background:var(--box);border-left:4px solid var(--acc)}
.lede{font-size:1.15rem;max-width:42rem;color:var(--mut)}
.btn{display:inline-block;background:var(--acc);color:var(--onacc);padding:.7rem 1.2rem;border-radius:6px;text-decoration:none;font-weight:600;min-height:44px;margin:.6rem 0 1rem}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(11rem,1fr));gap:.6rem;margin:1rem 0;padding:0;list-style:none}
.tiles li{min-width:0;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:.7rem .9rem}
.tiles b{display:block;font-size:.8rem;text-transform:uppercase;letter-spacing:.04em;color:var(--mut);font-weight:600}
@media (max-width:600px){.tiles{grid-template-columns:1fr 1fr}.tiles li{padding:.55rem .7rem;font-size:.92rem}}
.box{background:var(--box);border-left:4px solid var(--acc);padding:.8rem 1rem;margin:1rem 0;max-width:42rem}
.banner{background:var(--ban);border:1px solid var(--line);border-radius:6px;padding:.8rem 1rem;margin:1rem 0;max-width:42rem}
.toc{border:1px solid var(--line);border-radius:8px;padding:.6rem 1rem;margin:1.5rem 0;background:var(--card)}
.toc ol{margin:.3rem 0;padding-left:1.4rem}.toc li{margin:.2rem 0}.toc .wait{color:var(--mut);font-size:.9rem}
.prose{min-width:0}.prose>section>h2,.prose h2{margin-top:2.4rem;border-top:1px solid var(--line);padding-top:1rem;font-weight:650}
.prose p,.prose ul,.prose ol,.prose h3,.prose h4{max-width:42rem}.prose h3,.prose h4{font-weight:650}
section.part>h2{border-top:2px solid var(--fg)!important}
.toc.wide{display:none}.toc.narrow summary{padding:.2rem 0}
@media (min-width:1100px){.layout{display:grid;grid-template-columns:15rem minmax(0,1fr);gap:2.5rem}.toc.wide{display:block;position:sticky;top:110px;max-height:calc(100vh - 130px);overflow:auto;align-self:start;font-size:.92rem}.toc.narrow{display:none}}
.tw,.figw{overflow-x:auto;max-width:100%}table{border-collapse:collapse;font-size:.92rem;width:100%;min-width:32rem}
th,td{border:1px solid var(--line);padding:.4rem .55rem;vertical-align:top;text-align:left;overflow-wrap:anywhere}thead th{background:var(--box)}tbody th{font-weight:600}
.cite{font-size:.78em;text-decoration:none;white-space:nowrap}.cite.long{white-space:normal;overflow-wrap:anywhere}code{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:.85em;overflow-wrap:anywhere}
details{border:1px solid var(--line);border-radius:6px;padding:.5rem .9rem;margin:1rem 0;max-width:42rem}summary{cursor:pointer;font-weight:600;min-height:32px}
.fig{margin:1.5rem 0;max-width:46rem}.figt{font-weight:650;margin:.2rem 0 .6rem}.fig figcaption{color:var(--mut);font-size:.9rem;margin-top:.6rem}
.nums{margin:.6rem 0}.nums table{min-width:0}
.chart{list-style:none;margin:0;padding:0}.row{display:grid;grid-template-columns:15rem minmax(0,1fr);gap:.8rem;align-items:center;margin:.35rem 0;font-size:.92rem}
.rl{text-align:right}.track{position:relative;display:block;height:1.6rem}
.bars .hbar{display:inline-block;height:1.2rem;margin-top:.2rem;background:var(--bar);border-radius:3px;vertical-align:top}.bars .hbar.ours{background:var(--ours)}
.bars .val{display:inline-block;margin-left:.4rem;vertical-align:top;line-height:1.6rem}.bars .track{display:flex;align-items:flex-start;padding-right:2.5rem}
.dots .stem{position:absolute;left:0;top:.75rem;height:2px;background:var(--line)}.dots .dot{position:absolute;top:.35rem;width:.9rem;height:.9rem;margin-left:-.45rem;border-radius:50%;background:var(--bar)}
.dots .dot.hollow{background:transparent;border:3px solid var(--bar)}.dots .dot.unver{background:repeating-linear-gradient(45deg,var(--bar) 0 2px,transparent 2px 4px);border:2px solid var(--bar)}.dots .val{position:absolute;top:0;margin-left:.8rem;font-weight:650;line-height:1.6rem}
.dotplot .track{margin-right:3rem}.ticks{height:1.2rem;border-top:1px solid var(--line);margin-right:3rem}.ticks span{position:absolute;top:.1rem;transform:translateX(-50%);color:var(--mut);font-size:.8rem}.ticks span:first-child{transform:none}
.axis .rl{color:var(--mut);font-size:.8rem}
@media (max-width:600px){.row{grid-template-columns:1fr;gap:.1rem;margin:.5rem 0}.rl{text-align:left}}
.players{display:grid;grid-template-columns:repeat(auto-fit,minmax(13rem,1fr));gap:1rem}.players h4{margin:.2rem 0 .4rem;font-size:.95rem}
.players ul{list-style:none;margin:0;padding:0}.players li{border:1px solid var(--line);background:var(--box);border-radius:6px;padding:.35rem .6rem;margin:.3rem 0;font-size:.92rem}
.players .ev{color:var(--mut);font-size:.82rem;white-space:nowrap}.pl{color:var(--fg);text-decoration:none}.grp.ours h4{color:var(--ours)}.grp.ours li{border:2px solid var(--ours)}
.mgrid{display:grid;grid-template-columns:11rem repeat(5,minmax(0,1fr));gap:3px;font-size:.8rem}.mh{font-weight:650;text-align:center;padding:.2rem}
.md{padding:.4rem;font-weight:600}.mc{background:var(--box);border:1px solid var(--line);padding:.35rem;min-height:2.6rem}.mc span{display:block;line-height:1.35}
.oursT{color:var(--ours);font-weight:650}.claimed{border:1px dashed var(--line);border-radius:6px;padding:.5rem .7rem;margin:.6rem 0;font-size:.92rem}.mlist{display:none;font-size:.95rem}
@media (max-width:600px){.mgrid{display:none}.mlist{display:block}}
footer{border-top:1px solid var(--line);margin-top:3rem;padding:1.5rem 0 3rem;color:var(--mut);font-size:.9rem}footer p{margin:.3rem 0}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
"""


def page(title, desc, url, page_url, body, current, commit):
    t, d = E(title), E(desc)
    nav = "".join(f'<a href="index.html#{a}"' + (' aria-current="true"' if a == current else "") + f'>{E(n)}</a>' for a, n in NAV)
    img = url.rstrip("/") + "/card.png"
    return f"""<!doctype html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title><meta name="description" content="{d}">
<meta property="og:type" content="article"><meta property="og:title" content="{t}"><meta property="og:description" content="{d}">
<meta property="og:url" content="{E(page_url)}"><meta property="og:site_name" content="Sovereign Web: Factory deliveries"><meta property="og:locale" content="en_GB">
<meta property="og:image" content="{E(img)}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="F-0035 secure file transfer review: awaiting sign-off; conflict of interest stated">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{d}"><meta name="twitter:image" content="{E(img)}">
<style>{CSS}</style></head><body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="bar"><span class="id">{E(SHORT)}</span><span class="pill">Awaiting sign-off</span></div>
<div class="navw"><nav class="sec" aria-label="Sections" tabindex="0">{nav}</nav></div></header>
<main id="main">
{body}
</main>
<footer><div class="frame">
<p>F-0035 · <a href="{REPO}">repository</a> · <a href="https://github.com/SovereignWeb-Site/Site__Factory">the Factory's requests</a> · build <code>{E(commit)}</code></p>
<p>Made by cl-1.services.industry-review@dinis, <a href="{REPO}/tree/dev/review">checked by an independent critic</a>. Sources: <a href="sources.html">sources.html</a>, <a href="sources.json">sources.json</a>.</p>
<p>Conflict of interest: we sell SG/Send, which this review compares. · <a href="mailto:{CONTACT}">Contact us</a></p>
</div></footer>
</body></html>
"""


def main(draft, out, url, commit="dev"):
    draft, out = Path(draft), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    srcj = json.loads((draft / "sources.json").read_text())
    src = {s["id"]: s for s in srcj["sources"]}
    figs = json.loads((draft / "figures.json").read_text())
    md = (draft / "review.md").read_text()
    body_md = md.split("\n## 13.")[0]                    # never read the opinion chapter
    body_md = body_md[body_md.index("\n## 1."):]          # preamble replaced by the hero, boxes and "How to read this"
    chapters = re.split(r"\n(?=## )", body_md.strip())
    cited, toc, chap_html = {}, [], []
    total, c1, n1 = chart_sources(srcj["sources"])
    mk_inner, mk_nums = chart_market(figs["market"], src)
    pl_inner, pl_nums = chart_players(figs["players"], src)
    mt_inner, mt_nums = chart_maturity(figs["maturity"], src)
    fig_market = fig("fig-market", figs["market"]["title"], mk_inner,
                     "Each dot is one firm's estimate as it published it (USD billion), with its source id. The hollow dot is a wider market, not comparable. "
                     "Three firms put 2025 at USD 2.19 to 2.4 billion and one at USD 3.97 billion; these are vendor-sold estimates, not measurements. "
                     "† and a striped dot: " + E(figs["market"]["not_reread_note"]) + ".", mk_nums)
    extra = {
        "3": fig("fig-players", figs["players"]["title"], pl_inner,
                 "Vendors and services named in this chapter, in four groups, with ownership changes marked; each links to its source. SG/Send is ours (conflict of interest).", pl_nums),
        "8": fig("fig-maturity", figs["maturity"]["title"], mt_inner,
                 "Where the evidence read places each vendor, with its confidence; SG/Send in our colour, from its own records. "
                 "A blank cell is a gap in our reading, not a score. " + E(figs["maturity"]["claimed_rule"]), mt_nums),
    }
    for ch in chapters:
        head = ch.split("\n", 1)[0][3:].strip()
        num = head.split(".")[0]
        cid = "ch" + num
        rest = ch.split("\n", 1)[1] if "\n" in ch else ""
        toc.append(f'<li><a href="#{cid}">{E(head.split(". ", 1)[1] if ". " in head else head)}</a></li>')
        h = md_to_html(rest, src, cid, cited)
        if num == "8":  # technical detail folds away: the vendor placements under the model table
            h = re.sub(r"(<p>Where vendors sit.*?</p>\s*<ul>.*?</ul>)",
                       r"<details><summary>Technical details: where vendors sit, with sources</summary>\1</details>", h, count=1, flags=re.S)
        if num == "1":
            k = h.index("10 to 11.5%")
            e = h.index("</li>", k) + 5
            h = h[:e] + "</ul>" + fig_market + "<ul>" + h[e:]
        chap_html.append(f'<h2 id="{cid}">{E(head)}</h2>\n{h}\n{extra.get(num, "")}')
    toc.append('<li><a href="#ch13">Opinionated view and guidance</a> <span class="wait">(awaiting sign-off)</span></li>')
    chap_html.append('<h2 id="ch13">13. Opinionated view and guidance</h2>\n<p class="banner"><strong>Awaiting sign-off by Dinis Cruz.</strong> This chapter is not shown until he signs it.</p>')
    hero = f"""<div class="frame"><section class="hero" aria-labelledby="t">
<span class="pill">Industry review for investors</span>
<h1 id="t">{E(TITLE)}</h1>
<p class="lede">Is now a good time to enter secure file transfer, and where? The market now and in six and twelve months, who is in it, what AI agents change, and a maturity model to place vendors on.</p>
<p class="coi1"><strong>Conflict of interest:</strong> we sell SG/Send, which this review compares (more below).</p>
<a class="btn" href="#ch1">Read the summary</a>
<ul class="tiles">
<li><b>What</b>Draft 0.4, 13 chapters</li>
<li><b>Evidence</b>{total} sources, read 11 Dec 2026</li>
<li><b>Checks</b><a href="#checks">Independent critic: ready for Dinis</a></li>
<li><b>Status</b>Not yet: awaiting sign-off</li>
</ul></section>
<aside class="box">{COI}</aside>
<p class="banner">{BANNER}</p></div>"""
    result = f"""<div class="frame layout">
<nav class="toc wide" aria-label="Contents"><strong>Contents</strong><ol>{"".join(toc)}</ol></nav>
<div class="prose"><details class="toc narrow"><summary>Contents · 13 chapters</summary><nav aria-label="Contents (folded)"><ol>{"".join(toc)}</ol></nav></details>
<section id="result"><h2 id="how-to-read">Result: how to read this</h2>
<p>Each claim carries a small link such as [M25] to the source it rests on, with the date read and the quote relied on; each source links back to the chapters that cite it. Letters group the sources: M managed file transfer, C consumer and end-to-end services, K market size and regulation, A AI and agentic flows, F SG/Send's own records, T the template. <strong>Forecast</strong> marks a forecast; "uncertain" marks a claim we could not confirm.</p>
{"".join(chap_html)}
</section>
<section class="part" id="request"><h2>Request</h2>
<p>Factory request F-0035, asked by Dinis Cruz on 11 Dec 2026: a reusable template for an industry review for investors, an example of what a buyer receives, and a first delivery on secure file transfer comparing SG/Send, its options and services with the market, with an opinionated view kept apart for him to sign. The person who prompted the request is not named.</p></section>
<section class="part" id="how"><h2>How it was made</h2>
<p>The template came first (<a href="{REPO}/blob/dev/analysis/template.md">template.md</a>). Four fetch agents read public pages only, copying the quotes relied on; pages behind a bot check, login or paywall were not got around and are listed as not read. SG/Send facts came only from its own records, surveyed by the SG/Send cell. The review was written from sources.json alone.</p>
{fig("fig-sources", f"The evidence base: {total} sources by kind", c1, "From sources.json. SG/Send's own records in our colour.", n1)}
<details><summary>Technical details</summary><p>Drafts 0.1 to 0.4 are kept in Site__Agent__Conductor (site/factory/dinis-cruz/cl-1/services.industry-review/draft/). The site is built by <code>analysis/site-src/build.py</code> from review.md, sources.json and figures.json; every number in the charts is checked against its source quote at build. Share card: <code>analysis/site-src/card.mjs</code>.</p></details></section>
<section class="part" id="team"><h2>Team</h2><ul>
<li>Maker: cl-1.services.industry-review@dinis (research, writing, site).</li>
<li>Critic: cl-1.services.critic@dinis (independent re-fetch of every quote, replicate try, site review).</li>
<li>Conductor: cl-1.services.conductor@dinis; SG/Send facts: cl-1.send.conductor@dinis; design: cl-1.design@dinis.</li>
<li>Sign-off: Dinis Cruz.</li></ul></section>
<section class="part" id="time-cost"><h2>Time and cost</h2>
<p>From request (11 Dec 2026, 16:28 UTC) to the critic's "ready for Dinis" on the site (21:15 UTC the same day). The maker's session cost US$ 20.73 up to 12 Dec 03:29 UTC, as its own usage report gives it; the critic's, conductor's and design sessions are not counted here. No paid tools or paid data.</p></section>
<section class="part" id="checks"><h2>Checks</h2>
<p>An independent critic re-fetched every quote (168 of 188 confirmed word for word on its first pass, none missing from a page it could read, 19 not reachable from its container and listed), raised 15 fixes on draft 0.1 and one on 0.2, all met, and found the site matched draft 0.4 with no chapter 13 text. <a href="{REPO}/tree/dev/review">Read the reviews</a>.</p></section>
<section class="part" id="make-again"><h2>Make it again</h2>
<p>Anyone can check or rebuild this from its sources: <a href="{REPO}/blob/dev/analysis/replicate.md">replicate.md</a>. The template for a new industry: <a href="{REPO}/blob/dev/analysis/template.md">template.md</a>.</p></section>
<section class="part" id="sign-off"><h2>Sign-off</h2>
<p class="banner">{BANNER}</p></section>
</div></div>"""
    (out / "index.html").write_text(page(TITLE, DESC, url, url, hero + result, "result", commit))
    names = {"ch" + c.split("\n", 1)[0][3:].split(".")[0]: c.split("\n", 1)[0][3:].strip() for c in chapters}
    rows = []
    for s in srcj["sources"]:
        back = ", ".join(f'<a href="index.html#c-{c}-{s["id"]}">{E(names.get(c, c))}</a>' for c in cited.get(s["id"], [])) or "the template or a chart"
        note = ("<br><em>" + E(s["note"]) + "</em>") if s.get("note") else ""
        quotes = "<br>".join("“" + E(q) + "”" for q in s["quotes"])
        rows.append(f'<tr id="{E(s["id"])}"><th scope="row">{E(s["id"])}</th><td><a href="{E(s["url"])}">{E(s["title"])}</a><br>{E(s.get("by") or "")}{note}</td>'
                    f'<td>{E(s.get("date_read") or "")}</td><td>{quotes}</td><td>{back}</td></tr>')
    nr = "".join(f"<li>{E(x['url'])}: {E(x['why'])}</li>" for x in srcj.get("not_read", []))
    sb = (f'<div class="frame"><section class="hero" aria-labelledby="t"><h1 id="t">Sources</h1><p class="lede">{total} sources for the F-0035 review, each with the date read, the quote relied on and the chapters that cite it.</p></section>'
          f'<aside class="box">{COI}</aside><p class="banner">{BANNER}</p>'
          f'<div class="tw" tabindex="0" role="region" aria-label="Sources table"><table><thead><tr><th scope="col">Id</th><th scope="col">Source</th><th scope="col">Read</th><th scope="col">Quotes relied on</th><th scope="col">Cited in</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
          f'<details><summary>Technical details: pages we could not read, and why</summary><ul>{nr}</ul></details></div>')
    (out / "sources.html").write_text(page("Sources: " + TITLE, DESC, url, url.rstrip("/") + "/sources.html", sb, "", commit))
    (out / "sources.json").write_text(json.dumps(srcj, indent=2, ensure_ascii=False))
    (out / "card.html").write_text(f"""<!doctype html><html><head><meta charset="utf-8"><style>
body{{margin:0;width:1200px;height:630px;background:#0b5d5b;color:#fff;font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;display:flex;flex-direction:column;justify-content:space-between;padding:64px;box-sizing:border-box}}
h1{{font-size:68px;line-height:1.1;margin:0;font-weight:700}}p{{font-size:28px;margin:0}}.id{{opacity:.85}}.b{{background:#f3efe2;color:#1d1d1b;padding:14px 20px;font-size:24px;border-radius:6px}}</style></head>
<body><div><p class="id">F-0035 · Industry review for investors</p><h1>Secure file transfer</h1></div>
<p>{total} sources · market now, six and twelve months out · AI agents · a maturity model</p>
<p class="b">Awaiting sign-off · Conflict of interest: we sell SG/Send, which it compares.</p></body></html>""")


if __name__ == "__main__":
    main(*sys.argv[1:5])
