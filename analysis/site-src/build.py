#!/usr/bin/env python3
"""Build the F-0035 delivery site from review.md and sources.json.

Source only: run it inside the delivery repository, never here (no page is
served from this area until Dinis signs off). Usage:

    python3 build.py <draft-dir> <out-dir> <site-url>

Writes <out-dir>/index.html, <out-dir>/sources.html and copies sources.json.
The share card PNG is made by card.mjs from <out-dir>/card.html.
Section 13 (the opinion) is never read: the page shows the sign-off banner.
"""
import html, json, re, sys
from pathlib import Path

TITLE = "Secure file transfer: an industry review for investors"
DESC = ("Who is in the secure file transfer market, how it moves, what AI agents change, "
        "and a maturity model to place vendors on. Every claim sourced. "
        "Conflict of interest: we sell SG/Send, which it compares.")
BANNER = ("Opinionated view: awaiting sign-off by Dinis Cruz. "
          "Section 13 is not shown until he signs it.")


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\[([A-Z]\d+[^\]]*)\]",
               lambda m: '<a class="cite" href="sources.html">[' + m.group(1) + "]</a>", t)
    return t


def md_to_html(md):
    out, lines, i = [], md.split("\n"), 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1; continue
        if ln.startswith("#"):
            n = len(ln) - len(ln.lstrip("#"))
            text = ln[n:].strip()
            slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
            out.append(f'<h{n} id="{slug}">{inline(text)}</h{n}>'); i += 1; continue
        if ln.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].startswith(">"):
                buf.append(lines[i][1:].strip()); i += 1
            out.append('<aside class="box">' + inline(" ".join(buf)) + "</aside>"); continue
        if ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                if not re.match(r"^\|[\s\-|]+\|$", lines[i]):
                    rows.append([c.strip() for c in lines[i].strip("|").split("|")])
                i += 1
            head = "".join(f"<th>{inline(c)}</th>" for c in rows[0])
            body = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
            out.append(f'<div class="tw"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'); continue
        m = re.match(r"^(\s*)(- |\d+\. )", ln)
        if m:
            tag = "ol" if m.group(2)[0].isdigit() else "ul"
            items = []
            while i < len(lines) and re.match(r"^(- |\d+\. )", lines[i]):
                items.append(re.sub(r"^(- |\d+\. )", "", lines[i])); i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>"); continue
        buf = []
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#|>|\||- |\d+\. )", lines[i]):
            buf.append(lines[i]); i += 1
        out.append("<p>" + inline(" ".join(buf)) + "</p>")
    return "\n".join(out)


CSS = """
:root{--bg:#fbfaf7;--fg:#1d1d1b;--mut:#5b5b57;--acc:#0b5d5b;--box:#eef4f3;--warn:#fff4d6;--line:#d9d6cf}
@media (prefers-color-scheme:dark){:root{--bg:#141413;--fg:#ecebe6;--mut:#a6a59f;--acc:#6cc3bf;--box:#1f2a29;--warn:#3a3220;--line:#3a3936}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:17px/1.6 Georgia,serif}
main{max-width:46rem;margin:0 auto;padding:1.5rem 16px 4rem}
h1{font-size:1.9rem;line-height:1.2}h2{margin-top:2.2rem;border-top:1px solid var(--line);padding-top:1rem}
.box{background:var(--box);border-left:4px solid var(--acc);padding:.8rem 1rem;margin:1rem 0}
.banner{background:var(--warn);border:1px solid var(--line);padding:.8rem 1rem;font-weight:bold}
.tw{overflow-x:auto}table{border-collapse:collapse;font-size:.9rem;width:100%}th,td{border:1px solid var(--line);padding:.35rem .5rem;vertical-align:top;text-align:left}
a{color:var(--acc)}.cite{font-size:.8em;text-decoration:none}code{font-size:.85em}
footer{color:var(--mut);font-size:.85rem;margin-top:3rem}
"""


def page(title, desc, url, body, page_url=None):
    t, d = html.escape(title), html.escape(desc)
    page_url = page_url or url
    return f"""<!doctype html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title><meta name="description" content="{d}">
<meta property="og:type" content="article"><meta property="og:title" content="{t}"><meta property="og:description" content="{d}">
<meta property="og:url" content="{page_url}"><meta property="og:site_name" content="Sovereign Web: Factory deliveries"><meta property="og:locale" content="en_GB"><meta property="og:image" content="{url.rstrip('/')}/card.png">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{t}: conflict of interest stated; opinion awaiting sign-off">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{d}"><meta name="twitter:image" content="{url.rstrip('/')}/card.png">
<style>{CSS}</style></head><body><main>
{body}
<footer>Made for Factory request F-0035 by cl-1.services.industry-review@dinis, <a href="https://github.com/SovereignWeb-Site/Site__Delivery__F-0035__Secure-File-Transfer/tree/dev/review">checked by an independent critic</a>. Sources: <a href="sources.html">sources.html</a> and <a href="sources.json">sources.json</a>. Conflict of interest: we sell SG/Send.</footer>
</main></body></html>
"""


def main(draft, out, url):
    draft, out = Path(draft), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    md = (draft / "review.md").read_text()
    md = md.split("\n## 13.")[0]  # never carry anything past section 12 from the review
    md = re.sub(r"^Made on the F-0035 template.*$", "", md, flags=re.M)
    body = md_to_html(md)
    # review.md carries its own conflict box and banner right under the title
    body += f'\n<h2 id="13-opinionated-view-and-guidance">13. Opinionated view and guidance</h2>\n<p class="banner">{html.escape(BANNER)}</p>'
    (out / "index.html").write_text(page(TITLE, DESC, url, body))
    src = json.loads((draft / "sources.json").read_text())
    rows = "".join(
        f"<tr><td>{html.escape(s['id'])}</td><td><a href=\"{html.escape(s['url'])}\">{html.escape(s['title'])}</a><br>{html.escape(s.get('by') or '')}</td>"
        f"<td>{html.escape(s.get('date_read') or '')}</td><td>{'<br>'.join('“'+html.escape(q)+'”' for q in s['quotes'])}</td></tr>"
        for s in src["sources"])
    sb = (f"<h1>Sources</h1><aside class=\"box\">{html.escape(src['conflict_of_interest'])}</aside>"
          f"<div class=\"tw\"><table><thead><tr><th>Id</th><th>Source</th><th>Read</th><th>Quotes relied on</th></tr></thead><tbody>{rows}</tbody></table></div>")
    (out / "sources.html").write_text(page("Sources: " + TITLE, DESC, url, sb, url.rstrip("/") + "/sources.html"))
    (out / "sources.json").write_text(json.dumps(src, indent=2, ensure_ascii=False))
    (out / "card.html").write_text(f"""<!doctype html><html><head><meta charset="utf-8"><style>
body{{margin:0;width:1200px;height:630px;background:#0b5d5b;color:#fff;font-family:Georgia,serif;display:flex;flex-direction:column;justify-content:space-between;padding:64px;box-sizing:border-box}}
h1{{font-size:64px;line-height:1.1;margin:0}}p{{font-size:28px;margin:0}}.b{{background:#fff4d6;color:#1d1d1b;padding:14px 20px;font-size:24px}}</style></head>
<body><div><p>Industry review for investors</p><h1>Secure file transfer</h1></div>
<p>Market now, six and twelve months out, AI agents, a maturity model. Every claim sourced.</p>
<p class="b">Conflict of interest: we sell SG/Send, which it compares. Opinion awaiting sign-off.</p></body></html>""")


if __name__ == "__main__":
    main(*sys.argv[1:4])
