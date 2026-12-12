#!/usr/bin/env python3
"""Build the F-0035 delivery site from analysis/review.md, sources.json and figures.json.

Usage (from the repository root):
    python3 analysis/site-src/build.py analysis site <site-url> [<commit>]
then:
    node analysis/site-src/card.mjs site && rm site/card.html

Design: cl-1.design pass 1 (Site__Agent__Design d7f4863), the shared Factory delivery pattern.
Rules kept: the conflict-of-interest box on every page; the awaiting sign-off banner; section 13
(the opinion) is never read from review.md: the contents list marks it "awaiting sign-off" and the
page shows only its heading and a placeholder line. Infographics are SVG drawn from figures.json;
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
            out.append(f'<h{n + 1} id="{chapter}-{slug(text)}">{il(text)}</h{n + 1}>'); i += 1; continue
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


def fig(fid, title, svg, caption):
    return (f'<figure class="fig" id="{fid}"><div class="figw" tabindex="0" role="region" aria-label="{E(title)}">'
            f'{svg}</div><figcaption>{caption}</figcaption></figure>')


def svg_sources(src_list):
    groups = [("C", "Consumer and end-to-end services"), ("M", "Managed file transfer"), ("A", "AI and agentic flows"),
              ("K", "Market size and regulation"), ("F", "SG/Send's own records"), ("T", "Template")]
    counts = [(n, sum(1 for s in src_list if s["id"][0] == p)) for p, n in groups]
    total = sum(c for _, c in counts)
    mx = max(c for _, c in counts)
    W, row, left = 800, 44, 300
    h = 40 + row * len(counts)
    parts = [f'<svg viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" aria-labelledby="sv1t sv1d" class="chart">',
             f'<title id="sv1t">The evidence base: {total} sources by kind</title>',
             '<desc id="sv1d">' + E("; ".join(f"{n}: {c}" for n, c in counts)) + "</desc>"]
    for k, (n, c) in enumerate(counts):
        y = 20 + k * row
        w = (W - left - 70) * c / mx
        ours = " ours" if n.startswith("SG") else ""
        parts.append(f'<text x="{left - 12}" y="{y + 24}" text-anchor="end" class="lab">{E(n)}</text>')
        parts.append(f'<rect x="{left}" y="{y + 8}" width="{w:.1f}" height="24" rx="3" class="hbar{ours}"/>')
        parts.append(f'<text x="{left + w + 8:.1f}" y="{y + 26}" class="num">{c}</text>')
    parts.append("</svg>")
    return total, "".join(parts)


def svg_market(m, src):
    pts = sorted(m["points"], key=lambda p: (p["year"], p["value"])) + [m["wider"]]
    for p in pts:
        check_text(src, p["id"], p["text"])
    W, left, right, top, rh = 1000, 360, 60, 40, 34
    H = top + rh * len(pts) + 40
    vmax = 6.0
    x = lambda v: left + (W - left - right) * v / vmax
    desc = "; ".join(f'{p["firm"]} [{p["id"]}]: {p["value"]} {m["unit"]} for {p["year"]}' + (f' ({p["label"]})' if p.get("label") else "") for p in pts)
    parts = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="sv2t sv2d" class="chart">',
             f'<title id="sv2t">{E(m["title"])}</title>', f'<desc id="sv2d">{E(desc)}</desc>']
    yb = top + rh * len(pts)
    for v in range(0, 7):
        parts.append(f'<line x1="{x(v):.1f}" y1="{top - 10}" x2="{x(v):.1f}" y2="{yb}" class="grid"/>'
                     f'<text x="{x(v):.1f}" y="{yb + 22}" text-anchor="middle" class="ax">{v}</text>')
    parts.append(f'<text x="{W - right}" y="{top - 18}" text-anchor="end" class="ax">{E(m["unit"])}</text>')
    for k, p in enumerate(pts):
        y = top + k * rh + rh / 2
        wider = p is m["wider"]
        label = f'{p["firm"]}, {p["year"]} [{p["id"]}]' + (" (wider scope)" if wider else "")
        parts.append(f'<text x="{left - 14}" y="{y + 5:.0f}" text-anchor="end" class="small">{E(label)}</text>'
                     f'<line x1="{x(0):.1f}" y1="{y:.0f}" x2="{x(p["value"]):.1f}" y2="{y:.0f}" class="stem"/>'
                     f'<circle cx="{x(p["value"]):.1f}" cy="{y:.0f}" r="7" class="dot{" hollow" if wider else ""}"/>'
                     f'<text x="{x(p["value"]) + 14:.1f}" y="{y + 5:.0f}" class="small strong">{E(p["value"])}</text>')
    parts.append("</svg>")
    return "".join(parts)


def svg_players(p, src):
    W, colw, top, rowh = 1200, 285, 70, 46
    groups = p["groups"]
    h = top + rowh * max(len(g["items"]) for g in groups) + 30
    desc = " ".join(g["name"] + ": " + ", ".join(i["name"] + (f' ({i["event"]})' if i.get("event") else "") for i in g["items"]) + "." for g in groups)
    parts = [f'<svg viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" aria-labelledby="sv3t sv3d" class="chart">',
             f'<title id="sv3t">{E(p["title"])}</title>', f'<desc id="sv3d">{E(desc)}</desc>']
    for gi, g in enumerate(groups):
        gx = 20 + gi * (colw + 10)
        ours = g["name"].startswith("Ours")
        parts.append(f'<text x="{gx}" y="40" class="lab strong{" oursT" if ours else ""}">{E(g["name"])}</text>')
        for k, it in enumerate(g["items"]):
            if it["id"] not in src:
                sys.exit(f"figures.json: unknown source {it['id']}")
            if it.get("event_text"):
                check_text(src, it["id"], it["event_text"])
            y = top + k * rowh
            parts.append(f'<rect x="{gx}" y="{y}" width="{colw}" height="{rowh - 8}" rx="6" class="tile{" ourstile" if ours else ""}"/>'
                         f'<text x="{gx + 12}" y="{y + 24}" class="small">{E(it["name"])}</text>')
            if it.get("event"):
                parts.append(f'<text x="{gx + colw - 10}" y="{y + 24}" text-anchor="end" class="ev">{E(it["event"])}</text>')
    parts.append("</svg>")
    return "".join(parts)


def svg_maturity(m, src):
    dims = m["dimensions"]
    W, left, top, cw = 1160, 300, 60, 170
    lines = {}
    for p in m["placements"]:
        if p["id"] not in src:
            sys.exit(f"figures.json: unknown source {p['id']}")
        lines.setdefault((p["dim"], p["level"]), []).extend(
            ((ln.strip(), p.get("ours", False)) for ln in (p["who"] + " · " + p["confidence"]).split("|")))
    rhs = [max(58, 16 + 15 * max([len(lines.get((d + 1, lv), [])) for lv in range(1, 6)])) for d in range(len(dims))]
    ys = [top + sum(rhs[:d]) for d in range(len(dims))]
    h = top + sum(rhs) + 20
    desc = "; ".join(f'{dims[p["dim"] - 1]} level {p["level"]}: {p["who"].replace("|", " ")} (confidence {p["confidence"]})' for p in m["placements"])
    desc += ". Not evidenced: " + m["not_evidenced"]
    parts = [f'<svg viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" aria-labelledby="sv4t sv4d" class="chart">',
             f'<title id="sv4t">{E(m["title"])}</title>', f'<desc id="sv4d">{E(desc)}</desc>']
    for lv in range(1, 6):
        parts.append(f'<text x="{left + (lv - 0.5) * cw:.0f}" y="40" text-anchor="middle" class="lab strong">Level {lv}</text>')
    for d, name in enumerate(dims):
        y, rh = ys[d], rhs[d]
        parts.append(f'<text x="{left - 12}" y="{y + rh / 2 + 5:.0f}" text-anchor="end" class="lab">{E(name)}</text>')
        for lv in range(5):
            parts.append(f'<rect x="{left + lv * cw}" y="{y}" width="{cw - 4}" height="{rh - 4}" class="cell"/>')
            for k, (ln, ours) in enumerate(lines.get((d + 1, lv + 1), [])):
                parts.append(f'<text x="{left + lv * cw + 8}" y="{y + 15 + k * 15}" class="tiny{" oursT" if ours else ""}">{E(ln)}</text>')
    parts.append("</svg>")
    return "".join(parts)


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
nav.sec{max-width:68rem;margin:0 auto;overflow-x:auto;white-space:nowrap;padding:0 16px;-webkit-mask-image:linear-gradient(90deg,#000 88%,transparent);mask-image:linear-gradient(90deg,#000 88%,transparent)}
nav.sec a{display:inline-block;padding:.6rem .6rem;min-height:44px;text-decoration:none;color:var(--fg);font-size:.95rem}
nav.sec a[aria-current]{text-decoration:underline;text-underline-offset:6px}
.frame{max-width:68rem;margin:0 auto;padding:0 16px}
.hero{padding:2rem 0 .5rem}.hero h1{font-size:clamp(2rem,6vw,3.2rem);line-height:1.15;margin:.4rem 0 .6rem;font-weight:650}
.lede{font-size:1.15rem;max-width:42rem;color:var(--mut)}
.btn{display:inline-block;background:var(--acc);color:var(--onacc);padding:.7rem 1.2rem;border-radius:6px;text-decoration:none;font-weight:600;min-height:44px;margin:.6rem 0 1rem}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(11rem,1fr));gap:.6rem;margin:1rem 0;padding:0;list-style:none}
.tiles li{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:.7rem .9rem}
.tiles b{display:block;font-size:.8rem;text-transform:uppercase;letter-spacing:.04em;color:var(--mut);font-weight:600}
.box{background:var(--box);border-left:4px solid var(--acc);padding:.8rem 1rem;margin:1rem 0;max-width:42rem}
.banner{background:var(--ban);border:1px solid var(--line);border-radius:6px;padding:.8rem 1rem;margin:1rem 0;max-width:42rem}
.toc{border:1px solid var(--line);border-radius:8px;padding:.6rem 1rem;margin:1.5rem 0;background:var(--card)}
.toc ol{margin:.3rem 0;padding-left:1.4rem}.toc li{margin:.2rem 0}.toc .wait{color:var(--mut);font-size:.9rem}
.prose{min-width:0}.prose>section>h2,.prose h2{margin-top:2.4rem;border-top:1px solid var(--line);padding-top:1rem;font-weight:650}
.prose p,.prose ul,.prose ol,.prose h3,.prose h4{max-width:42rem}.prose h3,.prose h4{font-weight:650}
section.part>h2{border-top:2px solid var(--fg)!important}
@media (min-width:1100px){.layout{display:grid;grid-template-columns:15rem minmax(0,1fr);gap:2.5rem}.toc{position:sticky;top:110px;max-height:calc(100vh - 130px);overflow:auto;align-self:start;font-size:.92rem}}
.tw,.figw{overflow-x:auto;max-width:100%}table{border-collapse:collapse;font-size:.92rem;width:100%;min-width:32rem}
th,td{border:1px solid var(--line);padding:.4rem .55rem;vertical-align:top;text-align:left;overflow-wrap:anywhere}thead th{background:var(--box)}tbody th{font-weight:600}
.cite{font-size:.78em;text-decoration:none;white-space:nowrap}.cite.long{white-space:normal;overflow-wrap:anywhere}code{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:.85em;overflow-wrap:anywhere}
details{border:1px solid var(--line);border-radius:6px;padding:.5rem .9rem;margin:1rem 0;max-width:42rem}summary{cursor:pointer;font-weight:600;min-height:32px}
.fig{margin:1.5rem 0}.fig figcaption{color:var(--mut);font-size:.9rem;margin-top:.4rem;max-width:42rem}
svg.chart{display:block;max-width:100%;height:auto;font-family:system-ui,sans-serif}
@media (max-width:700px){svg.chart{max-width:none;width:720px}}
.chart .lab{fill:var(--fg);font-size:16px}.chart .strong{font-weight:650}.chart .num,.chart .small{fill:var(--fg);font-size:15px}.chart .tiny{fill:var(--fg);font-size:12.5px}
.chart .ax{fill:var(--mut);font-size:13px}.chart .grid{stroke:var(--line)}.chart .hbar{fill:var(--bar)}.chart .hbar.ours{fill:var(--ours)}
.chart .dot{fill:var(--bar)}.chart .stem{stroke:var(--line);stroke-width:2}.chart .dot.hollow{fill:none;stroke:var(--bar);stroke-width:3}
.chart .tile{fill:var(--box);stroke:var(--line)}.chart .ourstile{stroke:var(--ours);stroke-width:2}.chart .ev{fill:var(--mut);font-size:13px}
.chart .cell{fill:var(--box);stroke:var(--line)}.chart .oursT{fill:var(--ours);font-weight:650}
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
<nav class="sec" aria-label="Sections" tabindex="0">{nav}</nav></header>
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
    total, svg1 = svg_sources(srcj["sources"])
    extra = {
        "1": fig("fig-market", figs["market"]["title"], svg_market(figs["market"], src),
                 "Each dot is one firm's estimate as it published it (USD billion), with its source id. The hollow dot is a wider market, not comparable. "
                 "Three firms put 2025 at USD 2.19 to 2.4 billion and one at USD 3.97 billion; these are vendor-sold estimates, not measurements."),
        "3": fig("fig-players", figs["players"]["title"], svg_players(figs["players"], src),
                 "Vendors and services named in this chapter, in four groups, with ownership changes marked. SG/Send is ours (conflict of interest)."),
        "8": fig("fig-maturity", figs["maturity"]["title"], svg_maturity(figs["maturity"], src),
                 "Where the evidence read places each vendor, with its confidence; SG/Send in our colour, from its own records. "
                 "Not evidenced: " + E(figs["maturity"]["not_evidenced"]) + " A blank cell is a gap in our reading, not a score."),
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
        chap_html.append(f'<h2 id="{cid}">{E(head)}</h2>\n{h}\n{extra.get(num, "")}')
    toc.append('<li><a href="#ch13">Opinionated view and guidance</a> <span class="wait">(awaiting sign-off)</span></li>')
    chap_html.append('<h2 id="ch13">13. Opinionated view and guidance</h2>\n<p class="banner"><strong>Awaiting sign-off by Dinis Cruz.</strong> This chapter is not shown until he signs it.</p>')
    hero = f"""<div class="frame"><section class="hero" aria-labelledby="t">
<span class="pill">Industry review for investors</span>
<h1 id="t">{E(TITLE)}</h1>
<p class="lede">Is now a good time to enter secure file transfer, and where? The market now and in six and twelve months, who is in it, what AI agents change, and a maturity model to place vendors on.</p>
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
<nav class="toc" aria-label="Contents"><strong>Contents</strong><ol>{"".join(toc)}</ol></nav>
<div class="prose">
<section id="result"><h2 id="how-to-read">Result: how to read this</h2>
<p>Each claim carries a small link such as [M25] to the source it rests on, with the date read and the quote relied on; each source links back to the chapters that cite it. Letters group the sources: M managed file transfer, C consumer and end-to-end services, K market size and regulation, A AI and agentic flows, F SG/Send's own records, T the template. <strong>Forecast</strong> marks a forecast; "uncertain" marks a claim we could not confirm.</p>
{"".join(chap_html)}
</section>
<section class="part" id="request"><h2>Request</h2>
<p>Factory request F-0035, asked by Dinis Cruz on 11 Dec 2026: a reusable template for an industry review for investors, an example of what a buyer receives, and a first delivery on secure file transfer comparing SG/Send, its options and services with the market, with an opinionated view kept apart for him to sign. The person who prompted the request is not named.</p></section>
<section class="part" id="how"><h2>How it was made</h2>
<p>The template came first (<a href="{REPO}/blob/dev/analysis/template.md">template.md</a>). Four fetch agents read public pages only, copying the quotes relied on; pages behind a bot check, login or paywall were not got around and are listed as not read. SG/Send facts came only from its own records, surveyed by the SG/Send cell. The review was written from sources.json alone.</p>
{fig("fig-sources", "The evidence base", svg1, f"{total} sources by kind, from sources.json. SG/Send's own records in our colour.")}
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
