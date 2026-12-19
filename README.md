# ToolPickIndex — AI tool directory

A static, searchable AI tools directory and a Python bot that collects **pending** release announcements from public Atom/RSS feeds. No paid APIs, dependencies, tracking pixels, or credentials required.

## Quick start

Requires Python 3.10+.

```bash
python bot/build.py
cp site/tools.json docs/tools.json
python bot/generate_pages.py
python -m http.server 8000 --directory docs
```

Open http://localhost:8000 in your browser. **Do not** double-click `index.html`; browsers may block local JSON loading.

## Run research

```bash
python bot/research.py
```

This accesses the public feeds listed in `data/sources.json`, and writes `data/review_queue.json`. Internet access is required for live discovery. A failed source prints a warning without crashing other sources. Release announcements are not new-tool discoveries by themselves; they are change-monitoring candidates. Additional trusted feeds can be added to expand discovery.

## Editorial workflow

1. Inspect `data/review_queue.json` for newly discovered release announcements.
2. Visit original sources and verify claims, product category, and pricing.
3. Add or edit tool entries in `data/tools.json` with `status: "approved"` only after review. Set `score: null` until hands-on testing is complete.
4. Run `python bot/build.py` to update `site/tools.json`, copy it to `docs/tools.json`, and run `python bot/generate_pages.py` to generate detail pages, the directory fallback, editorial comparison guides, and sitemap.
5. Commit changes to publish. The bot **never** automatically approves a listing, creates an unsupported rating, or writes affiliate links.

## Automated research on GitHub

The `.github/workflows/research.yml` workflow runs once daily (GitHub schedules are not guaranteed exact), and can be triggered manually from the Actions tab. It commits pending candidates to the repository. GitHub Actions minutes and permissions are subject to plan/repository limits. For zero-cost simplicity, use a **public** repository, where standard hosted Actions and GitHub Pages are typically free under current platform terms. Review third-party GitHub Actions before using them in sensitive repositories.

## Editorial maintenance and reporting

Run `python bot/editorial_audit.py` for a read-only review backlog (or
`python bot/editorial_audit.py --json` for structured counts). The default
30-day review threshold can be changed with `--max-age-days`; use
`--as-of YYYY-MM-DD` for a reproducible snapshot. The report identifies
missing review metadata and official references, incomplete tool descriptions,
and approved tools without a focused guide. Pending release announcements and
enrichment suggestions are counted separately from published listings.

Launch checks and the existing daily research workflow append the Markdown
report to their GitHub Actions job summaries. The audit needs no credentials,
network calls or new paid services. It never approves queue entries, visits
affiliate links, assigns ratings, changes the catalog or verifies source claims
by itself. Review flagged items using the provider's official information, then
make intentional editorial updates through the existing publication controls.

## Publish the website for free

Production hosting: Cloudflare Pages, GitHub repository `Hucobizai/aitoolrank`, branch `main`, framework preset None, empty build command, build output directory `docs`. The preferred public address is https://toolpickindex.com/. The legacy `site/` folder is only a prototype and not the production output.

1. Create a GitHub account and a **public** repository, e.g. `aitoolrank`.
2. Upload the files in this folder, preserving paths. You can use GitHub's **Add file → Upload files** interface, or Git locally.
3. Go to **Settings → Pages**, choose **Deploy from a branch**, branch `main`, folder `/docs`. A prebuilt `docs/` directory is included. After editing `data/tools.json`, run `python bot/build.py`, copy only `site/tools.json` to `docs/tools.json`, and run `python bot/generate_pages.py` before committing. The `docs/` folder is the maintained public site; do not replace its homepage or script with the older prototype in `site/`.
4. Open the Pages URL GitHub provides, typically `https://USERNAME.github.io/aitoolrank/`.

## Constraints and next steps

- Twenty-seven comparison guides are authored in data/guides.json. New workflow guides include direct official documentation references. Tool-level editorial notes and official information links are stored in data/tools.json; editorial review dates refer to desk research and do not indicate a hands-on benchmark.
- The directory contains manually curated listings. The public pages show each catalog review date; pricing and features are not checked live and should be verified with the official provider.
- The bot monitors release feeds, not the entire internet; it does not run a local language model or automatically test tools. This is intentional for a reliable $0 MVP.
- `score: null` means **not tested/ranked**. Future rankings should include repeatable test cases, citations, test dates, and human editorial approval.
- Feed hosts can rate-limit, move URLs, or change format. The bot logs failures. The optional official-website enrichment fetch remains disabled; only explicitly approved enrichment suggestions may enter the catalog.
- GitHub Pages is static hosting; no server-side personalized AI chatbot is included.
- Free services may have quotas; no cloud infrastructure is deployed automatically from this archive.
- Editorial, affiliate and privacy policy is published at `docs/policy/index.html`. Cloudflare Web Analytics is enabled for the Cloudflare Pages project; no custom click tracker or additional paid service is installed.

## Tests

```bash
python -m compileall -q bot tests
python -m unittest discover -s tests -v
python bot/test_safe_fetch.py
node --test tests/test_directory.js
```


## Affiliate publication controls

`data/affiliate_links.json` is a separate manual approval list. Keep it empty until a provider issues an actual referral URL and its publication is authorized. A disabled entry needs only the tool ID and `"status": "disabled"`. An approved entry requires the tool ID, `"status": "approved"`, the exact provider-issued public `url`, its checked `verified_host`, the official `program_url`, and the ISO `approved_on` date. Do not store credentials, payment details, private API keys, or application data in this repository. Check program requirements and test the destination before publication. The build joins only approved links for already-approved catalog tools; the research bot never modifies this file. Official product/pricing links remain unchanged, and every commercial link is visibly disclosed and marked `rel="sponsored"`. Rebuild the dataset and HTML using the usual publishing workflow; no referral affects matching, comparison order or scoring.
