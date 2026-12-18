# AI ToolRank — $0 MVP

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

## Publish the website for free

1. Create a GitHub account and a **public** repository, e.g. `aitoolrank`.
2. Upload the files in this folder, preserving paths. You can use GitHub's **Add file → Upload files** interface, or Git locally.
3. Go to **Settings → Pages**, choose **Deploy from a branch**, branch `main`, folder `/docs`. A prebuilt `docs/` directory is included. After editing `data/tools.json`, run `python bot/build.py`, copy only `site/tools.json` to `docs/tools.json`, and run `python bot/generate_pages.py` before committing. The `docs/` folder is the maintained public site; do not replace its homepage or script with the older prototype in `site/`.
4. Open the Pages URL GitHub provides, typically `https://USERNAME.github.io/aitoolrank/`.

## Constraints and next steps

- Six comparison guides are authored in data/guides.json. Tool-level editorial notes and official information links are stored in data/tools.json; editorial review dates refer to desk research and do not indicate a hands-on benchmark.
- The directory contains manually curated listings. The public pages show each catalog review date; pricing and features are not checked live and should be verified with the official provider.
- The bot monitors release feeds, not the entire internet; it does not run a local language model or automatically test tools. This is intentional for a reliable $0 MVP.
- `score: null` means **not tested/ranked**. Future rankings should include repeatable test cases, citations, test dates, and human editorial approval.
- Feed hosts can rate-limit, move URLs, or change format. The bot logs failures. The optional official-website enrichment fetch remains disabled; only explicitly approved enrichment suggestions may enter the catalog.
- GitHub Pages is static hosting; no server-side personalized AI chatbot is included.
- Free services may have quotas; no cloud infrastructure is deployed automatically from this archive.
- Add an affiliate disclosure before monetizing, and a privacy policy before collecting visitor data.

## Tests

```bash
python -m compileall -q bot tests
python -m unittest discover -s tests -v
python bot/test_safe_fetch.py
node --test tests/test_directory.js
```

## ToolPickIndex / Cloudflare deployment (staged migration)

The current GitHub Pages directory `docs/` remains operational under its existing URL during the migration. Build the separate branded static site:

```bash
python bot/build.py
cp site/tools.json docs/tools.json
python bot/generate_pages.py
python bot/build_toolpickindex.py
python -m unittest discover -s tests -v
python -m http.server 8000 --directory dist
```

The `dist/` output has ToolPickIndex branding, root-domain canonical tags and sitemap, robots.txt, a custom 404, and static security headers. The old property's Google Search Console verification tag is intentionally omitted. It does not activate analytics, affiliate links or paid services.

For Cloudflare Pages, connect only this repository in the Git integration, choose the intended production branch, framework preset **None**, repository root, build command `python bot/build_toolpickindex.py` and output directory `dist`. The existing research workflow generates `docs/`; the Cloudflare build derives the new site from those committed files. For preview deployment use the migration branch before promoting. Do not connect the custom domain until HTTPS, the catalog, mobile layout, all links and sitemap pass on the hosting preview. The domain remains registered at Namecheap.

After preview validation and activation, connect `toolpickindex.com`, set the `www` redirect, verify Search Console ownership and submit `https://toolpickindex.com/sitemap.xml`. Plan path-matched redirects from the old GitHub Pages property before retiring it. Do not change the existing production workflow or nameservers merely to test a preview. Cloudflare account/Git integration authorization and any new paid service require the owner's approval.
