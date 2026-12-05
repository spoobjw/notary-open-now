#!/usr/bin/env python3
"""Check the rendered site in docs/: internal links/anchors, required tags, sitemap coverage.
Usage: python3 tools/check_site.py [--dir local-preview] [--external]   (reads base URL from sitemap.xml)"""
import json, re, sys, subprocess
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse, urldefrag, unquote

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config.json").read_text())
DOCS = ROOT / (sys.argv[sys.argv.index("--dir")+1] if "--dir" in sys.argv else CFG["output_dir"])
sm = (DOCS / "sitemap.xml").read_text()
locs = re.findall(r"<loc>(.*?)</loc>", sm)
base = re.match(r"(https?://[^/]+)(/.*?)?[^/]*$", locs[0])
origin = urlparse(locs[0]).scheme + "://" + urlparse(locs[0]).netloc
home = [l for l in locs if urlparse(l).path.rstrip("/") == urlparse(locs[0]).path.rsplit("/", 1)[0].rstrip("/") or l == locs[0]]
# base path = shortest sitemap path
bp = min((urlparse(l).path for l in locs), key=len).rstrip("/")


class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.links = []; s.ids = set(); s.meta = {}; s.title = ""; s.h1 = 0; s.t = False; s.canon = None; s.ld = 0
    def handle_starttag(s, tag, a):
        a = dict(a)
        if "id" in a: s.ids.add(a["id"])
        if tag in ("a", "link") and a.get("href"): s.links.append(a["href"])
        if tag in ("script", "img") and a.get("src"): s.links.append(a["src"])
        if tag == "meta" and a.get("name"): s.meta[a["name"]] = a.get("content", "")
        if tag == "link" and a.get("rel") == "canonical": s.canon = a["href"]
        if tag == "title": s.t = True
        if tag == "h1": s.h1 += 1
        if tag == "script" and a.get("type") == "application/ld+json": s.ld += 1
    def handle_endtag(s, tag):
        if tag == "title": s.t = False
    def handle_data(s, d):
        if s.t: s.title += d


def to_file(path):
    path = unquote(path)
    if bp and path.startswith(bp + "/") or path == bp:
        path = path[len(bp):]
    elif bp:
        return None
    f = DOCS / path.lstrip("/")
    if f.is_dir(): f = f / "index.html"
    return f if f.exists() else None


errs, warns, ext = [], [], set()
pages = {}
for f in sorted(DOCS.rglob("*.html")):
    p = P(); p.feed(f.read_text(encoding="utf8")); pages[f] = p
n_links = 0
for f, p in pages.items():
    rel = f.relative_to(DOCS)
    if f.name != "404.html":
        if not p.title.strip(): errs.append(f"{rel}: no <title>")
        if not p.meta.get("description"): errs.append(f"{rel}: no meta description")
        elif len(p.meta["description"]) > 175: warns.append(f"{rel}: description {len(p.meta['description'])} chars")
        if not p.canon: errs.append(f"{rel}: no canonical")
        if p.h1 != 1: errs.append(f"{rel}: {p.h1} h1 tags")
        txt = f.read_text(encoding="utf8")
        if "Last checked" not in txt and "Last updated" not in txt and str(rel) != "index.html":
            errs.append(f"{rel}: no last-checked/updated date")
    for href in p.links:
        n_links += 1
        u = urlparse(href)
        if u.scheme in ("http", "https"):
            if u.netloc == urlparse(origin).netloc and u.path.startswith(bp or "/"):
                pass  # same-site absolute (canonical) handled below
            else:
                ext.add(href); continue
        if href.startswith("mailto:"): continue
        if u.scheme in ("http", "https"):
            path, frag = u.path, u.fragment
        else:
            path, frag = urldefrag(href)[0] or "/" + str(rel), urldefrag(href)[1]
            if not path.startswith("/"):
                errs.append(f"{rel}: relative link {href}"); continue
        tf = to_file(path)
        if tf is None: errs.append(f"{rel}: broken link {href}"); continue
        if frag and frag not in pages.get(tf, P()).ids and tf in pages:
            errs.append(f"{rel}: missing anchor {href}")
# sitemap coverage
for l in locs:
    if to_file(urlparse(l).path) is None: errs.append(f"sitemap URL has no file: {l}")
site_pages = {str(f.relative_to(DOCS)) for f in pages if f.name != "404.html"}
in_map = {str((to_file(urlparse(l).path)).relative_to(DOCS)) for l in locs if to_file(urlparse(l).path)}
for m in sorted(site_pages - in_map): errs.append(f"page not in sitemap: {m}")
if not (DOCS / "robots.txt").exists(): errs.append("no robots.txt")
print(f"pages={len(site_pages)} links_checked={n_links} external_unique={len(ext)} base_path='{bp}'")
for w in warns: print("WARN", w)
for e in errs: print("ERR ", e)
if "--external" in sys.argv:
    bad = 0
    for u in sorted(ext):
        r = subprocess.run(["curl", "-sL", "-o", "/dev/null", "-m", "25", "-A", "Mozilla/5.0", "-w", "%{http_code}", u], capture_output=True, text=True)
        code = r.stdout.strip()
        if not code.startswith("2"):
            bad += 1; print(f"EXT  {code} {u}")
    print(f"external non-2xx: {bad}/{len(ext)} (gov sites often block bots; review manually)")
print("OK" if not errs else f"{len(errs)} error(s)")
sys.exit(1 if errs else 0)
