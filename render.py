#!/usr/bin/env python3
"""Static site generator for NotaryOpenNow. Only dependency: the `markdown` package.

  python3 render.py                 # production build -> docs/ (uses base_url from config.json)
  python3 render.py --preview       # local build -> local-preview/ (git-ignored), localhost base URL
  python3 render.py --base-url URL  # override base URL

Content: content/*.md (front matter + Markdown). Data: data/fees.json. See ops/PUBLISHING.md.
"""
import argparse, datetime, html, json, re, shutil, sys
from pathlib import Path
from urllib.parse import urlparse
import markdown

ROOT = Path(__file__).resolve().parent
CFG = json.loads((ROOT / "config.json").read_text())
FEES = json.loads((ROOT / "data" / "fees.json").read_text())
TODAY = datetime.date.today().isoformat()

STATUS_LABEL = {"verified": "Verified", "partial": "Partly verified", "unverified": "Unverified"}
HUBS = {
    "free": ("Free notaries", "/free/"),
    "open": ("Open-now notaries", "/open/"),
    "online": ("Online notarization", "/online/"),
    "states": ("State-by-state guides", "/states/"),
}
REQUIRED = ["title", "description", "path", "last_checked"]


def parse_front(text, name):
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        sys.exit(f"{name}: missing front matter")
    meta = {}
    for line in m.group(1).splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        k, _, v = line.partition(":")
        v = v.strip()
        if v.startswith("[") and v.endswith("]"):
            v = [x.strip().strip("'\"") for x in v[1:-1].split(",") if x.strip()]
        else:
            v = v.strip("'\"")
        meta[k.strip()] = v
    for r in REQUIRED:
        if not meta.get(r):
            sys.exit(f"{name}: front matter needs '{r}'")
    if not (meta["path"].startswith("/") and meta["path"].endswith("/")):
        sys.exit(f"{name}: path must start and end with /")
    return meta, m.group(2)


def esc(s):
    return html.escape(str(s), quote=True)


class Site:
    def __init__(self, base_url):
        self.base_url = base_url.rstrip("/") + "/"
        self.base_path = urlparse(self.base_url).path.rstrip("/")
        self.pages = []

    def href(self, p):
        return self.base_path + p

    def abs(self, p):
        return self.base_url.rstrip("/") + p

    def rewrite(self, h):
        # root-relative links in content -> prefixed with base path
        return re.sub(r'(href|src)="/(?!/)', lambda m: f'{m.group(1)}="{self.base_path}/', h)

    # ---------- shortcodes ----------
    def fees_table(self):
        rows = []
        for s in FEES["states"]:
            src = "".join(f'<a href="{esc(u)}" rel="nofollow noopener">{esc(l)}</a>' for l, u in s["sources"])
            note = f'<div class="small">{esc(s["note"])}</div>' if s.get("note") else ""
            rows.append(
                f'<tr id="{s["abbr"].lower()}" data-name="{esc(s["name"].lower())} {s["abbr"].lower()}">'
                f'<td class="st">{esc(s["name"])}</td><td><strong>{esc(s["fee"])}</strong></td>'
                f'<td>{esc(s["detail"])}{note}<div class="small">{esc(s["cite"])}</div></td>'
                f'<td>{esc(s["remote"])}</td>'
                f'<td><span class="badge {s["status"]}">{STATUS_LABEL[s["status"]]}</span></td>'
                f'<td class="src">{src}</td></tr>'
            )
        return (
            '<label class="small" for="statefilter">Filter by state</label><br>'
            '<input class="filter" id="statefilter" type="search" placeholder="Type a state name or abbreviation" aria-label="Filter states">'
            '<div class="tablewrap"><table class="fees" id="feetable"><thead><tr>'
            "<th>State</th><th>Maximum fee (in person)</th><th>What the source says</th>"
            "<th>Remote online (NNA chart, secondary)</th><th>Status</th><th>Sources</th></tr></thead><tbody>"
            + "".join(rows)
            + "</tbody></table></div>"
            "<script>(function(){var i=document.getElementById('statefilter');if(!i)return;"
            "i.addEventListener('input',function(){var q=i.value.toLowerCase().trim();"
            "document.querySelectorAll('#feetable tbody tr').forEach(function(r){"
            "r.style.display=(!q||r.getAttribute('data-name').indexOf(q)>-1)?'':'none';});});})();</script>"
        )

    def ron_fees_table(self):
        data = json.loads((ROOT / "data" / "ron_fees.json").read_text())
        rows = []
        for s in data["states"]:
            name = esc(s["name"])
            target = s.get("guide") or f'/notary-fees-by-state/#{s["abbr"].lower()}'
            name = f'<a href="{target}">{name}</a>'
            src = "".join(f'<a href="{esc(u)}">{esc(l)}</a>' for l, u in s["sources"])
            detail = esc(s["detail"]).replace("unverified", "<strong>unverified</strong>")
            rows.append(
                f'<tr id="ron-{s["abbr"].lower()}"><td class="st">{name}</td>'
                f'<td><strong>{esc(s["fee"])}</strong></td><td>{detail}</td>'
                f'<td class="src">{src}</td></tr>'
            )
        return (
            '<div class="tablewrap"><table class="plain ron"><thead><tr>'
            "<th>State</th><th>Remote or electronic notary fee</th><th>Details</th><th>Source</th>"
            "</tr></thead><tbody>" + "".join(rows) + "</tbody></table></div>"
        )

    def ron_states_table(self, category):
        data = json.loads((ROOT / "data" / "ron_states.json").read_text())
        rows = []
        for s in data["states"]:
            if s["category"] != category:
                continue
            target = s.get("guide") or f'/notary-fees-by-state/#{s["abbr"].lower()}'
            src = "".join(f'<a href="{esc(u)}">{esc(l)}</a>' for l, u in s["sources"])
            def fmt(v):
                if v == "Unverified":
                    return "<strong>unverified</strong>"
                return esc(v)
            rows.append(
                f'<tr id="ron-state-{s["abbr"].lower()}"><td class="st"><a href="{esc(target)}">{esc(s["name"])}</a></td>'
                f'<td>{fmt(s["detail"])}</td><td>{fmt(s["date"])}</td><td class="src">{src}</td></tr>'
            )
        return (
            '<div class="tablewrap"><table class="plain ron"><thead><tr>'
            "<th>State</th><th>What the state source says</th><th>Effective date</th><th>Source</th>"
            "</tr></thead><tbody>" + "".join(rows) + "</tbody></table></div>"
        )

    def coverage(self):
        c = {"verified": 0, "partial": 0, "unverified": 0}
        for s in FEES["states"]:
            c[s["status"]] += 1
        return c

    def state_index(self):
        items = "".join(
            f'<li><a href="{"/notary-fees-by-state/"}#{s["abbr"].lower()}">{esc(s["name"])}</a> '
            f'<span class="small">{esc(s["fee"])}</span></li>' for s in FEES["states"]
        )
        return f'<ul class="states">{items}</ul>'

    def page_list(self, hub):
        ps = [p for p in self.pages if p["meta"].get("hub") == hub and p["meta"].get("type") == "article"]
        ps.sort(key=lambda p: p["meta"].get("published", ""), reverse=True)
        if not ps:
            return '<p class="small">New guides are added here as they are published.</p>'
        return "<ul class=\"pagelist\">" + "".join(
            f'<li><a href="{p["meta"]["path"]}">{esc(p["meta"]["title"])}</a> '
            f'<span class="small">(checked {esc(p["meta"]["last_checked"])})</span></li>' for p in ps) + "</ul>"

    def latest(self, n):
        ps = [p for p in self.pages if p["meta"].get("type") == "article"]
        ps.sort(key=lambda p: p["meta"].get("published", ""), reverse=True)
        return "<ul class=\"pagelist\">" + "".join(
            f'<li><a href="{p["meta"]["path"]}">{esc(p["meta"]["title"])}</a></li>' for p in ps[:n]) + "</ul>"

    def cards(self):
        blurbs = {
            "free": "What the law says about free notarizations, and what to check before you go.",
            "open": "A checklist for finding a notary outside business hours, and how travel fees work.",
            "online": "Remote online notarization: what it is, typical fees and state rules.",
            "states": "State fee limits with sources, plus state-specific guides.",
        }
        return '<div class="cards">' + "".join(
            f'<div class="card"><h3><a href="{p}">{esc(t)}</a></h3><p>{esc(blurbs[k])}</p>'
            f'<a class="more" href="{p}">Open {esc(t.lower())} &rarr;</a></div>'
            for k, (t, p) in HUBS.items()) + "</div>"

    def expand(self, body):
        def rep(m):
            name, _, arg = m.group(1).partition(":")
            name = name.strip(); arg = arg.strip()
            if name == "fees_table": return self.fees_table()
            if name == "ron_fees_table": return self.ron_fees_table()
            if name == "ron_states_table": return self.ron_states_table(arg)
            if name == "ron_fees_count": return str(len(json.loads((ROOT / "data" / "ron_fees.json").read_text())["states"]))
            if name == "state_index": return self.state_index()
            if name == "pages": return self.page_list(arg)
            if name == "latest": return self.latest(int(arg or 5))
            if name == "cards": return self.cards()
            if name == "coverage":
                c = self.coverage(); return f'{c["verified"]} verified, {c["partial"]} partly verified, {c["unverified"]} unverified'
            if name == "verified_count": return str(self.coverage()["verified"])
            if name == "site_name": return CFG["site_name"]
            if name == "fees_checked": return FEES["checked"]
            if name == "nna_updated": return FEES["nna_updated"]
            sys.exit(f"unknown shortcode {{{{{m.group(1)}}}}}")
        return re.sub(r"\{\{\s*([^}]+?)\s*\}\}", rep, body)

    # ---------- layout ----------
    def layout(self, meta, inner, kind="page"):
        path = meta["path"]
        title = meta["title"] if path == "/" else f'{meta["title"]} | {CFG["site_name"]}'
        canon = self.abs(path)
        nav = "".join(
            f'<a href="{self.href(n["path"])}"{" aria-current=\"page\"" if path.startswith(n["path"]) else ""}>{esc(n["label"])}</a>'
            for n in CFG["nav"])
        ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": CFG["site_name"], "url": self.base_url}] if path == "/" else []
        crumbs = [("Home", "/")]
        hub = meta.get("hub")
        if hub in HUBS and path != HUBS[hub][1]:
            crumbs.append((HUBS[hub][0], HUBS[hub][1]))
        if path != "/":
            crumbs.append((meta["title"], path))
            ld.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": n, "item": self.abs(p)} for i, (n, p) in enumerate(crumbs)]})
        if meta.get("type") == "article":
            ld.append({"@context": "https://schema.org", "@type": "Article", "headline": meta["title"],
                       "description": meta["description"], "dateModified": meta["last_checked"],
                       "datePublished": meta.get("published", meta["last_checked"]),
                       "mainEntityOfPage": canon, "author": {"@type": "Organization", "name": CFG["owner_label"]},
                       "publisher": {"@type": "Organization", "name": CFG["site_name"]}})
        crumb_html = ""
        if path != "/":
            parts = [f'<a href="{self.href(p)}">{esc(n)}</a>' for n, p in crumbs[:-1]] + [esc(crumbs[-1][0])]
            crumb_html = '<div class="crumbs">' + " &rsaquo; ".join(parts) + "</div>"
        ldhtml = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)
        footer_links = [("Free", "/free/"), ("Open now", "/open/"), ("Online", "/online/"), ("States", "/states/")]
        legal = [("About &amp; methodology", "/about/"), ("Affiliate disclosure", "/affiliate-disclosure/"), ("Privacy", "/privacy/")]
        fl = "".join(f'<li><a href="{self.href(p)}">{n}</a></li>' for n, p in footer_links)
        ll = "".join(f'<li><a href="{self.href(p)}">{n}</a></li>' for n, p in legal)
        contact = CFG.get("contact_email") or ""
        contact_html = (f'<br>Contact: <a href="mailto:{esc(contact)}">{esc(contact)}</a>' if contact else "")
        gsv = (f'<meta name="google-site-verification" content="{esc(CFG["google_site_verification"])}" />\n' if path == "/" and CFG.get("google_site_verification") else "")
        return f"""<!doctype html>
<html lang="{CFG['language']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(meta['description'])}">
<link rel="canonical" href="{esc(canon)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(meta['description'])}">
<meta property="og:type" content="{'article' if meta.get('type')=='article' else 'website'}">
<meta property="og:url" content="{esc(canon)}">
<meta name="robots" content="index,follow">
{gsv}<link rel="stylesheet" href="{self.href('/style.css')}">
{ldhtml}
</head>
<body>
<header class="site"><div class="wrap"><a class="brand" href="{self.href('/')}">{esc(CFG['site_name'])}</a><nav class="main" aria-label="Main">{nav}</nav></div></header>
{inner[0]}
<main class="wrap">
{crumb_html}
{inner[1]}
</main>
<footer class="site"><div class="wrap"><div class="cols">
<div><strong>{esc(CFG['site_name'])}</strong><br>{esc(CFG['tagline'])}<br>Independent. No pay-for-placement.{contact_html}</div>
<ul style="list-style:none;padding:0;margin:0">{fl}</ul>
<ul style="list-style:none;padding:0;margin:0">{ll}</ul>
</div>
<p class="small">General information only. Not legal advice, and not a statement about whether any document is valid. Fee limits change; confirm with your state's official source. &copy; {CFG['copyright_year']} {esc(CFG['site_name'])}.</p></div></footer>
</body></html>"""

    def build_page(self, p):
        meta, body = p["meta"], p["body"]
        md = markdown.markdown(self.expand(body), extensions=["extra", "sane_lists"], output_format="html5")
        md = md.replace("<table>", '<div class="tablewrap"><table class="plain">').replace("</table>\n", "</table></div>\n") if "<table>" in md else md
        md = self.rewrite(md)
        kind = meta.get("type", "page")
        head = ""
        if kind == "home":
            hero = (f'<div class="hero"><div class="wrap"><h1>{esc(meta["title"])}</h1>'
                    f'<p class="lede">{esc(meta["description"])}</p>'
                    f'<a class="btn" href="{self.href("/notary-fees-by-state/")}">See maximum notary fees by state</a></div></div>')
            inner = (hero, md)
        else:
            lc = esc(meta["last_checked"])
            label = "Last checked" if kind in ("article", "hub") else "Last updated"
            disclaimer = ""
            if kind == "article":
                disclaimer = ('<div class="notice">General information, not legal advice. We do not say whether any document is valid or '
                              'acceptable; ask the agency or party that requires it.</div>')
            inner = ("", f'<h1>{esc(meta["title"])}</h1><p class="meta">{label}: <time datetime="{lc}">{lc}</time></p>'
                         f"{disclaimer}{md}")
        return self.layout(meta, inner)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--base-url")
    a = ap.parse_args()
    base = a.base_url or ("http://localhost:8000/" if a.preview else CFG["base_url"])
    site = Site(base)
    for f in sorted((ROOT / "content").glob("*.md")):
        meta, body = parse_front(f.read_text(), f.name)
        if len(meta["description"]) > 170:
            print(f"warn: {f.name} description {len(meta['description'])} chars (aim <=160)")
        site.pages.append({"meta": meta, "body": body, "file": f.name})
    paths = [p["meta"]["path"] for p in site.pages]
    if len(paths) != len(set(paths)):
        sys.exit("duplicate paths")
    out = ROOT / ("local-preview" if a.preview else CFG["output_dir"])
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for p in site.pages:
        d = out / p["meta"]["path"].strip("/")
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(site.build_page(p), encoding="utf8")
    shutil.copy(ROOT / "static" / "style.css", out / "style.css")
    (out / ".nojekyll").write_text("\n")
    # 404
    meta404 = {"title": "Page not found", "description": "That page does not exist.", "path": "/404/", "last_checked": TODAY, "type": "page"}
    inner = ("", f'<h1>Page not found</h1><p>Try the <a href="{site.href("/")}">home page</a> or the <a href="{site.href("/notary-fees-by-state/")}">fee guide</a>.</p>')
    h404 = site.layout(meta404, inner).replace('content="index,follow"', 'content="noindex"')
    h404 = re.sub(r'<link rel="canonical"[^>]*>\n|<meta property="og:url"[^>]*>\n', '', h404)
    (out / "404.html").write_text(h404, encoding="utf8")
    # sitemap + robots
    urls = "".join(f"<url><loc>{esc(site.abs(p['meta']['path']))}</loc><lastmod>{esc(p['meta']['last_checked'])}</lastmod></url>" for p in site.pages)
    (out / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {site.abs('/sitemap.xml')}\n")
    print(f"Rendered {len(site.pages)} pages -> {out} (base {site.base_url})")


if __name__ == "__main__":
    main()
