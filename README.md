# NotaryOpenNow

Static directory of notary fee limits and finder guides. Source: `content/*.md` (Markdown + front matter) and `data/fees.json`. Rendered site: `docs/` (local, gitignored); deployed to the `gh-pages` branch, served by GitHub Pages.

    python3 render.py                      # production build into docs/
    python3 tools/check_site.py            # lint: links, anchors, titles, descriptions, sitemap
    python3 render.py --preview && python3 -m http.server 8000 -d local-preview   # local preview

Requires Python 3.12+ and `pip install markdown`. Site name, base URL and nav live in `config.json`. See `ops/PUBLISHING.md` for the nightly workflow.

General information only. Not legal advice. Report errors via issues.
