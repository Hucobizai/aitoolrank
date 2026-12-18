"""Build the ToolPickIndex static site without changing the existing GitHub Pages site."""
from pathlib import Path
import json
import re
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[1]
OLD_ORIGIN = "https://hucobizai.github.io/aitoolrank"
ORIGIN = "https://toolpickindex.com"
BRAND = "ToolPickIndex"


def build(output: Path) -> None:
    source = ROOT / "docs"
    output = output.resolve()
    if output != (ROOT / "dist").resolve():
        raise ValueError("Production build output must be the repository's dist directory.")
    # Build in a temporary sibling directory, preserving the existing artifact on failure.
    with tempfile.TemporaryDirectory(prefix=".toolpickindex-", dir=ROOT) as temp:
        target = Path(temp) / "site"
        shutil.copytree(source, target)
        for page in target.rglob("*.html"):
            content = page.read_text(encoding="utf-8")
            content = content.replace(OLD_ORIGIN, ORIGIN).replace("AI ToolRank", BRAND)
            # Search Console verification belongs to the old property.
            content = re.sub(r'<meta\s+name="google-site-verification"[^>]*>', "", content)
            page.write_text(content, encoding="utf-8")
        home = target / "index.html"
        content = home.read_text(encoding="utf-8")
        content = content.replace("Find your next AI tool", "Discover AI tools for your workflow")
        content = content.replace("Build smarter.<br><em>Choose better AI tools.</em>", "Find the right AI tool.<br><em>Make your next project easier.</em>")
        content = content.replace("TOOL FINDER · BETA", "TOOL FINDER")
        content = content.replace('<a href="#guides">Guides</a>', '<a href="#directory">Tools</a><a href="#finder">Find a tool</a><a href="#guides">Guides</a>')
        content = content.replace('<section class="section"><div class="section-heading"><div><span class="eyebrow">EXPLORE</span>', '<section class="section" id="directory"><div class="section-heading"><div><span class="eyebrow">EXPLORE</span>')
        # Keep search controls beside the directory they filter; leave the guided finder in the hero area.
        start = content.index('<div class="search">')
        end = content.index('</div>', start) + len('</div>')
        search = content[start:end]
        content = content[:start] + '<div class="hero-actions"><a class="primary-link" href="#finder">Find a tool</a><a class="secondary-link" href="#directory">Browse the directory</a></div>' + content[end:]
        # The directory lives immediately below the workflow guides, before comparison.
        directory_start = content.index('<section class="section" id="directory">')
        directory_end = content.index('</section>', directory_start) + len('</section>')
        directory = content[directory_start:directory_end].replace('<div id="cards"', search + '<div id="cards"', 1)
        content = content[:directory_start] + content[directory_end:]
        compare = content.index('<section class="section" id="compare">')
        content = content[:compare] + directory + content[compare:]
        content = content.replace("Research information, not purchase advice.", "Compare independently. Always verify details with the provider.")
        home.write_text(content, encoding="utf-8")
        sitemap = target / "sitemap.xml"
        sitemap.write_text(sitemap.read_text(encoding="utf-8").replace(OLD_ORIGIN, ORIGIN), encoding="utf-8")
        (target / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {ORIGIN}/sitemap.xml\n", encoding="utf-8")
        (target / "style.css").write_text((ROOT / "deploy/toolpickindex.css").read_text(encoding="utf-8"), encoding="utf-8")
        (target / "404.html").write_text(
            '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>Page not found | ToolPickIndex</title><link rel="stylesheet" href="/style.css"></head><body><main class="wrap"><section class="hero"><h1>Page not found</h1><p>The tool or guide may have moved.</p><a class="primary-link" href="/">Browse ToolPickIndex</a></section></main></body></html>\n', encoding="utf-8")
        (target / "_headers").write_text("/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: DENY\n  Permissions-Policy: camera=(), microphone=(), geolocation=()\n", encoding="utf-8")
        if output.exists():
            shutil.rmtree(output)
        shutil.move(target, output)
    records = json.loads((output / "tools.json").read_text(encoding="utf-8"))
    print(f"Built ToolPickIndex: {len(records)} tool listings, {len(list((output / 'guides').glob('*/index.html')))} guides.")


if __name__ == "__main__":
    build(ROOT / "dist")
