# PUBLISHING: how a nightly run ships exactly one page

Site root: `/workspace/notary-site`. Generator: `render.py` (Python 3.12+, `pip install markdown`). Output: `docs/` (local only, gitignored). Branch `main` holds the source; branch `gh-pages` holds the rendered site at its root (GitHub Pages serves `gh-pages` `/`).
Live site: https://spoobjw.github.io/notary-open-now/  |  Repo: https://github.com/spoobjw/notary-open-now
Site name, base URL and nav are in `config.json` (change the name or domain in one place, then re-render).

## Nightly steps
1. `cd /workspace/notary-site`. Open `ops/BACKLOG.md`; take the highest-priority row with status `todo`.
2. **Research and verify** (see checklist). Take notes; never state a fact you did not read in a source you can link.
3. **Create one content file** `content/<slug>.md` (slug = last path segment). Front matter template:

       ---
       title: <H1 and title tag, <= 70 chars>
       description: <meta description, 120-160 chars>
       path: /section/slug/            # starts and ends with /
       type: article                   # article for content pages
       hub: free                       # one of free | open | online | states
       published: YYYY-MM-DD
       last_checked: YYYY-MM-DD        # date you read the sources
       ---
       Markdown body. Link internally with root-relative paths, e.g. [fees](/notary-fees-by-state/#ca).
       Shortcodes: {{fees_table}} {{state_index}} {{pages:<hub>}} {{latest:5}} {{coverage}} {{fees_checked}}

   If the page uses new data, add it to `data/` (fees: `data/fees.json`) rather than hard-coding numbers in several places.
4. **Link it in**: add at least 2 internal links from existing pages (the hub list updates itself via `{{pages:<hub>}}`; add contextual links from related pages too) and 3+ links out of the new page to related pages.
5. **Render and lint**: `python3 render.py && python3 tools/check_site.py` (must print `OK`). Optional external-link check: `python3 tools/check_site.py --external` (gov sites often block bots; investigate any 404, ignore 403/000 if the page opens in a browser/WebFetch).
6. **Preview** (optional): `python3 render.py --preview && python3 -m http.server 8000 -d local-preview`.
7. **Record**: add a line to `ops/CHANGELOG.md` (`YYYY-MM-DD | /path/ | title | note`); set the BACKLOG row to `done YYYY-MM-DD`.
8. **Deploy** (see below), then confirm the live URL returns 200.

## Deploy (commit + push)
`gh`/git are not authenticated on this box; deploy through the GitHub connector (`user-GitHub-xai`, account spoobjw) with `push_files` and `delete_file`. Two branches, two pushes:
- `main` = source (everything not in `.gitignore`: config, content, data, ops, render.py, static, tools, README).
- `gh-pages` = contents of local `docs/` at the branch root. GitHub Pages was auto-enabled by creating this branch (the API/connector cannot change the Pages source; if it ever stops serving, Brian sets Settings > Pages > Branch = `gh-pages` / root). Pages rebuilds on each push.

Steps (run the *production* build first: `python3 render.py && python3 tools/check_site.py`, never `--preview`):
1. **Site (gh-pages):** `python3 tools/deploy_manifest.py --target site > /tmp/deploy_site.json`. It diffs `docs/` against the live branch (public GitHub API, blob SHAs; stateless) and prints `{"branch","chunks":[[{"path","content":"$file:/abs"} x<=4],...],"deleted":[...]}`. For each chunk call `push_files` (`owner: spoobjw`, `repo: notary-open-now`, `branch: gh-pages`, `message: "Publish: <page title> (n/N)"`, `files` = chunk). For each path in `deleted` call `delete_file` on `gh-pages`.
2. **Source (main):** same with `--target source` and `branch: main`.
3. **Constraints:** the tool layer allows at most 4 `$file:` values per `push_files` call (hence chunks of 4), and calls on one branch must run **sequentially** (parallel calls fail with "not a fast forward"). `delete_file` is one file per call. A nightly page changes about 8-9 site files and about 3-4 source files, i.e. roughly 3-4 `push_files` calls in total. Do site first, then source (or vice versa), never both at once.
4. **Verify nothing is left over:** re-run both `deploy_manifest.py` commands; each should report `0 to push ... 0 to delete`.
5. **Confirm live** (Pages takes 1-2 minutes): `curl -sI https://spoobjw.github.io/notary-open-now/<path>/` returns 200, and `curl -s https://spoobjw.github.io/notary-open-now/sitemap.xml | grep <slug>`.
If a push fails, stop and report the exact error; do not try other credentials. No custom domain.

## Quality checklist (all must be true)
- [ ] Every number, date and policy claim links to an official or first-party source (statute, rule, SOS/agency page, company's own page). Unverified items are labelled **unverified**, never guessed.
- [ ] Read the source text yourself; do not rely on a search snippet or third-party chart alone. Cross-check against NNA/another chart; investigate mismatches.
- [ ] Unit stated (per act, per signature, per document); effective date for recent law changes.
- [ ] `last_checked` set to today; "Last checked" shows on the page.
- [ ] No advice about whether a document is valid, acceptable, or legally sufficient. Use "ask the agency or party that requires the document".
- [ ] No pay-for-placement; if any link is affiliate/referral: `rel="sponsored"`, disclosure beside the link, and `content/affiliate-disclosure.md` updated first.
- [ ] Title unique (<= 70 chars), meta description 120-160 chars, one H1, short intro that answers the query in the first paragraph.
- [ ] Internal links: >= 3 outgoing, >= 2 incoming (hub list + one contextual link).
- [ ] `python3 tools/check_site.py` prints OK (no broken links/anchors; page in sitemap).
- [ ] Mobile check: table or long content scrolls within its container; no horizontal page scroll (screenshot with `google-chrome --headless=new --no-sandbox --window-size=390,900 --screenshot=...` if unsure).
- [ ] CHANGELOG and BACKLOG updated; deploy done; live URL returns 200.

## Do-not list
Never buy domains, sign up for services, email anyone, or add affiliate links without Brian's approval of that specific action. Log outreach in `OUTREACH_LOG.md`.
