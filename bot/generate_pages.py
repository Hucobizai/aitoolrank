
"""Generate SEO-friendly pages for approved ToolPickIndex listings."""

import hashlib
import html
import json
import re
from pathlib import Path
from urllib.parse import quote

try:
    from .build import load_published_records, https_link
except ImportError:
    from build import load_published_records, https_link

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "tools.json"
OUTPUT = ROOT / "docs" / "tools"
BASE_URL = "https://toolpickindex.com"


def escape(value):
    return html.escape(str(value or ""), quote=True)


def load_guides():
    guides = json.loads((ROOT / "data/guides.json").read_text(encoding="utf-8"))
    catalog = json.loads(SOURCE.read_text(encoding="utf-8"))
    known = {tool["id"] for tool in catalog}
    categories = {tool["category"] for tool in catalog}
    ids = set()
    broad_categories = set()
    for guide in guides:
        slug = guide["id"]
        category = guide["category"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) or slug in ids:
            raise ValueError("Duplicate or unsafe guide ID")
        if category not in categories:
            raise ValueError(f"Unknown guide category: {category}")
        ids.add(slug)
        for field in ("title", "description", "intro", "trial"):
            if not isinstance(guide.get(field), str) or not guide[field].strip():
                raise ValueError(f"Missing {field}: {slug}")
        if not isinstance(guide.get("checks"), list) or not guide["checks"] or any(
            not isinstance(check, str) or not check.strip() for check in guide["checks"]
        ):
            raise ValueError(f"Missing checks: {slug}")
        if "sources" in guide:
            sources = guide["sources"]
            if not isinstance(sources, list) or not sources or any(
                not isinstance(source, dict)
                or not isinstance(source.get("label"), str)
                or not source["label"].strip()
                or not https_link(source.get("url"))
                for source in sources
            ):
                raise ValueError(f"Invalid guide sources: {slug}")
        if "tool_ids" not in guide:
            if category in broad_categories:
                raise ValueError(f"Duplicate category overview: {category}")
            broad_categories.add(category)
            continue
        chosen = guide["tool_ids"]
        if (not isinstance(chosen, list) or len(chosen) < 2
                or any(not isinstance(tool_id, str) or tool_id not in known for tool_id in chosen)
                or len(set(chosen)) != len(chosen)):
            raise ValueError(f"Invalid focused guide tools: {slug}")
        fits = guide.get("fits", {})
        if set(fits) != set(chosen) or any(not isinstance(fit, str) or not fit.strip() for fit in fits.values()):
            raise ValueError(f"Missing tool-specific guidance: {slug}")
        sections = guide.get("sections", [])
        if len(sections) < 2 or any(
            not isinstance(section.get(key), str) or not section[key].strip()
            for section in sections for key in ("heading", "body")
        ):
            raise ValueError(f"Missing editorial sections: {slug}")
        for field in ("decision", "reviewed"):
            if not isinstance(guide.get(field), str) or not guide[field].strip():
                raise ValueError(f"Missing {field}: {slug}")
    return guides


def guide_tools(guide, tools):
    """An explicitly scoped guide is published only when all referenced tools are approved."""
    rows = {tool["id"]: tool for tool in tools if tool["status"] == "approved"}
    if "tool_ids" in guide:
        return [rows[tool_id] for tool_id in guide["tool_ids"]] if all(
            tool_id in rows for tool_id in guide["tool_ids"]
        ) else []
    return sorted((tool for tool in rows.values() if tool["category"] == guide["category"]),
                  key=lambda tool: tool["name"].casefold())


def related_guides(guide, guides, tools):
    ids = {tool["id"] for tool in guide_tools(guide, tools)}
    return [g for g in guides if g["id"] != guide["id"] and
            (g["category"] == guide["category"] or ids.intersection(
                tool["id"] for tool in guide_tools(g, tools))) ]


def sentence(value):
    text = str(value or "").strip()
    return text if not text or text.endswith((".", "!", "?")) else text + "."


def guide_links(guides, prefix):
    return "".join(
        f'<a class="guide-link" href="{prefix}{quote(g["id"])}/"><strong>{escape(g["title"])}</strong>'
        f'<span>{escape(g["description"])}</span></a>' for g in guides
    )


def update_section(text, start, end, content):
    if text.count(start) != 1 or text.count(end) != 1 or start not in text.split(end)[0]:
        raise ValueError("Homepage markers missing or ambiguous")
    prefix, remainder = text.split(start, 1)
    _, suffix = remainder.split(end, 1)
    return prefix + start + "\n" + content + "\n" + end + suffix


def affiliate_link(tool):
    """Keep the official destination available; disclose any commercial alternative at the link."""
    url = tool.get("affiliate_url")
    if not url:
        return ""
    return (f'<p class="affiliate-link"><a href="{escape(url)}" target="_blank" '
            'rel="sponsored nofollow noopener noreferrer">Affiliate link ↗</a>'
            '<span> — we may earn a commission if you purchase through this link.</span></p>')


def generate_page(tool, approved, guides):
    name = str(tool["name"])
    slug = str(tool["id"])
    category = str(tool["category"])
    summary = str(tool["summary"])
    pricing = str(tool.get("pricing") or "Check official pricing.")
    website = str(tool["url"])
    pricing_url = str(tool.get("pricing_url") or website)
    pricing_label = "View project lifecycle notice ↗" if tool.get("lifecycle") == "archived" else "View official pricing ↗"
    reviewed = str(tool.get("verified") or "Not recorded")
    features = tool.get("features", [])
    features_html = ""

    if isinstance(features, list) and features:
        features_html = (
            "<h2>Key Features</h2>\n<ul>\n"
            + "\n".join(
                f"<li>{escape(feature)}</li>"
                for feature in features
                if isinstance(feature, str) and feature.strip()
            )
            + "\n</ul>"
        )

    guidance = ""
    if tool.get("use_case") and tool.get("evaluation_tip"):
        guidance = (
            f'<h2>When to consider {escape(name)}</h2><p>{escape(sentence(tool["use_case"]))}</p>'
            f'<h2>How to evaluate it</h2><p>{escape(tool["evaluation_tip"])}</p>'
        )
    evidence = ""
    if tool.get("editorial_source"):
        evidence = (
            f'<p class="muted fine">Editorial guidance updated {escape(tool.get("editorial_reviewed"))}. '
            f'<a href="{escape(tool["editorial_source"])}" target="_blank" rel="noopener noreferrer">'
            'Official product information ↗</a>. This is a desk review, not a hands-on test.</p>'
        )
    related = sorted((t for t in approved if t["category"] == category and t["id"] != slug), key=lambda t: t["name"].casefold())
    related_html = ""
    if related:
        related_html = '<h2>Other tools to compare</h2><ul class="related-list">' + "".join(
            f'<li><a href="../{quote(t["id"])}/">{escape(t["name"])}</a> — {escape(t["summary"])}</li>' for t in related
        ) + "</ul>"
    matches = [g for g in guides if any(t["id"] == slug for t in guide_tools(g, approved))]
    if matches:
        related_html += '<h2>Guides for this tool</h2><ul class="related-list">' + "".join(
            f'<li><a href="../../guides/{quote(g["id"])}/">{escape(g["title"])}</a></li>'
            for g in matches
        ) + "</ul>"
    canonical = f"{BASE_URL}/tools/{quote(slug)}/"
    title = f"{name} - Features, Pricing & Overview | ToolPickIndex"
    description = f"Explore {name}: {summary}"[:155]

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(description)}">
  <meta name="robots" content="index,follow">
  <link rel="canonical" href="{escape(canonical)}">
  <link rel="stylesheet" href="../../style.css">
</head>
<body>
  <header>
    <div class="wrap nav">
      <a class="brand" href="../../"><span class="brand-mark" aria-hidden="true">✦</span> ToolPickIndex</a>
      <a href="../../policy/">Editorial &amp; privacy policy</a>
    </div>
  </header>

  <main class="wrap">
    <section class="hero">
      <span class="eyebrow">{escape(category)}</span>
      <h1>{escape(name)}</h1>
      <p>{escape(summary)}</p>
    </section>

    <section class="section editorial">
      <h2>Who it is for</h2>
      <p>{escape(", ".join(tool.get("best_for") or [tag.replace("-", " ").title() for tag in tool.get("tags", []) if isinstance(tag, str)]))}</p>
{features_html}
      {guidance}
      <h2>Pricing</h2>
      <p>{escape(pricing)}</p>

      <p>
        <a href="{escape(pricing_url)}"
           target="_blank" rel="noopener noreferrer">
          {pricing_label}
        </a>
      </p>

      <h2>Explore {escape(name)}</h2>
      <p>
        <a href="{escape(website)}"
           target="_blank" rel="noopener noreferrer">
          Visit official website ↗
        </a>
      </p>
      {affiliate_link(tool)}

      <p class="muted fine">
        Original catalog review: {escape(reviewed)}. Features and prices may have changed. Verify current details with the provider.
      </p>
      {evidence}
    </section>

    <section class="section editorial">
      {related_html}
      <a href="../../">← Browse all AI tools</a>
    </section>
  </main>
</body>
</html>
"""


def generate_guide(guide, tools, guides=None):
    title = guide["title"]
    canonical = f'{BASE_URL}/guides/{guide["id"]}/'
    checks = "".join(f'<li>{escape(check)}</li>' for check in guide["checks"])
    selected = guide_tools(guide, tools)
    focused = "tool_ids" in guide
    cards = []
    for t in selected:
        fit = guide.get("fits", {}).get(t["id"], t.get("use_case") or t["summary"])
        source = ""
        if focused:
            pricing_label = "Read lifecycle notice ↗" if t.get("lifecycle") == "archived" else "Check current pricing ↗"
            source = (
                f'<a href="{escape(t["editorial_source"] if t.get("editorial_source") else t["url"])}" '
                'target="_blank" rel="noopener noreferrer">Official product information ↗</a>'
                f'<a href="{escape(t.get("pricing_url") or t["url"])}" target="_blank" '
                f'rel="noopener noreferrer">{pricing_label}</a>'
            )
        cards.append(
            f'<article class="tool"><h3><a href="../../tools/{quote(t["id"])}/">{escape(t["name"])}</a></h3>'
            f'<p>{escape(fit)}</p><div class="price">{escape(t.get("pricing") or "Check official pricing")}</div>'
            f'<a href="../../tools/{quote(t["id"])}/">Read the tool overview →</a>{source}{affiliate_link(t)}</article>'
        )
    cards_html = "\n".join(cards)
    decision = ""
    sections = ""
    review = "Listed alphabetically; no performance ranking or hands-on test is implied."
    if not focused and guide.get("reviewed"):
        review = f"Editorial review: {escape(guide['reviewed'])}. " + review
    if focused:
        decision = f'<div class="decision"><h2>How to choose</h2><p>{escape(guide["decision"])}</p></div>'
        sections = "".join(f'<h2>{escape(section["heading"])}</h2><p>{escape(section["body"])}</p>'
                           for section in guide["sections"])
        review = (f'Editorial desk research: {escape(guide["reviewed"])}. '
                  'The order follows the comparison topic, not a performance ranking. No hands-on test is claimed.')
    sources_html = ""
    if guide.get("sources"):
        sources_html = '<h2>Official references</h2><ul class="related-list">' + "".join(
            f'<li><a href="{escape(source["url"])}" target="_blank" rel="noopener noreferrer">{escape(source["label"])} ↗</a></li>'
            for source in guide["sources"]
        ) + "</ul>"
    other_guides = related_guides(guide, guides or [], tools)
    more = ('<section class="section"><h2>Related guides</h2><div class="guide-grid">'
            + guide_links(other_guides, "../") + '</div></section>') if other_guides else ""
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)} | ToolPickIndex</title>
  <meta name="description" content="{escape(guide["description"])}">
  <link rel="canonical" href="{escape(canonical)}">
  <link rel="stylesheet" href="../../style.css">
</head>
<body>
  <header><div class="wrap nav"><a class="brand" href="../../"><span class="brand-mark" aria-hidden="true">✦</span> ToolPickIndex</a><a href="../../#guides">All comparison guides</a></div></header>
  <main class="wrap">
    <section class="hero guide-hero"><span class="eyebrow">{escape(guide["category"])}</span><h1>{escape(title)}</h1><p>{escape(guide["intro"])}</p></section>
    <section class="guide-summary editorial">{decision}<p class="muted fine">{review} Prices, access and rights can change; confirm details with providers.</p></section>
    <section class="section"><h2>Explore the options</h2><div class="grid">{cards_html}</div></section>
    <section class="section editorial">{sections}<h2>What to compare</h2><ul>{checks}</ul><h2>A practical first test</h2><p>{escape(guide["trial"])}</p>{sources_html}<p><a href="../../#compare">Compare two tools →</a></p><p><a href="../../#guides">← Browse other guides</a></p></section>
    {more}
  </main>
  <footer><div class="wrap">ToolPickIndex • Independent tool discovery • Check current details with official providers. <a href="../../policy/">Editorial &amp; privacy policy</a></div></footer>
</body>
</html>
"""




def main():
    approved = load_published_records()
    guides = load_guides()
    active_guides = [guide for guide in guides if guide_tools(guide, approved)]

    OUTPUT.mkdir(parents=True, exist_ok=True)

      # Remove generated pages for tools that are no longer approved.
    approved_ids = {str(tool["id"]) for tool in approved}

    for page_dir in OUTPUT.iterdir():
        if page_dir.is_dir() and page_dir.name not in approved_ids:
            index_file = page_dir / "index.html"
            if index_file.exists():
                index_file.unlink()
                page_dir.rmdir()

    count = 0

    for tool in approved:
        slug = str(tool["id"])
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
            raise ValueError(f"Unsafe tool ID: {slug}")

        page_dir = OUTPUT / slug
        page_dir.mkdir(parents=True, exist_ok=True)
        (page_dir / "index.html").write_text(
            generate_page(tool, approved, active_guides), encoding="utf-8"
        )
        count += 1

    guide_output = ROOT / "docs" / "guides"
    guide_output.mkdir(parents=True, exist_ok=True)
    active_guide_ids = {g["id"] for g in active_guides}
    for path in guide_output.glob("*/index.html"):
        if path.parent.name not in active_guide_ids:
            path.unlink()
            path.parent.rmdir()
    for guide in active_guides:
        directory = guide_output / guide["id"]
        directory.mkdir(exist_ok=True)
        (directory / "index.html").write_text(generate_guide(guide, approved, active_guides), encoding="utf-8")

    # Generate a sitemap for the homepage, active comparison guides, and approved tool pages.
    urls = [f"{BASE_URL}/", f"{BASE_URL}/policy/"]

    for tool in approved:
        slug = str(tool["id"])
        urls.append(f"{BASE_URL}/tools/{quote(slug)}/")

    urls.extend(f'{BASE_URL}/guides/{guide["id"]}/' for guide in active_guides)

    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(
            f"  <url><loc>{html.escape(url)}</loc></url>\n"
            for url in urls
        )
        + "</urlset>\n"
    )

    (ROOT / "docs" / "sitemap.xml").write_text(
        sitemap, encoding="utf-8"
    )

    homepage = ROOT / "docs" / "index.html"
    start = "<!-- AI_TOOLRANK_DIRECTORY_START -->"
    end = "<!-- AI_TOOLRANK_DIRECTORY_END -->"
    fallback = "\n".join(
        f'  <li><a href="tools/{quote(str(tool["id"]))}/">{escape(tool["name"])}</a></li>'
        for tool in sorted(approved, key=lambda item: str(item["name"]).casefold())
    )
    original = homepage.read_text(encoding="utf-8")
    original = update_section(original, start, end, fallback)
    groups = []
    for category in dict.fromkeys(g["category"] for g in active_guides):
        category_guides = [g for g in active_guides if g["category"] == category]
        label = {"AI Agents": "Agents & automation", "Vibe Coding": "Coding & app building",
                 "AI Video": "Video & creative work", "AI Audio": "Audio, voice & transcription",
                 "AI Research": "Research & analysis", "AI Assistants": "General AI assistants"}.get(category, category)
        groups.append(f'<section class="guide-group"><h3>{escape(label)}</h3><div class="guide-grid">'
                      + guide_links(category_guides, "guides/") + '</div></section>')
    original = update_section(original, "<!-- AI_TOOLRANK_GUIDES_START -->", "<!-- AI_TOOLRANK_GUIDES_END -->", "\n".join(groups))
    # Keep the script and catalog in sync even if a visitor has cached an older release.
    asset_version = hashlib.sha256(
        (ROOT / "docs" / "app.js").read_bytes() + (ROOT / "docs" / "tools.json").read_bytes()
    ).hexdigest()[:16]
    original, script_count = re.subn(r'src="app\.js(?:\?v=[0-9a-f]+)?"',
        f'src="app.js?v={asset_version}"', original)
    if script_count != 1:
        raise ValueError("Expected exactly one directory script")
    homepage.write_text(original, encoding="utf-8")


    print(f"Generated {count} approved AI tool pages.")
    print(f"Generated {len(active_guides)} comparison guides.")
    print(f"Generated sitemap with {len(urls)} URLs.")


if __name__ == "__main__":
    main()
