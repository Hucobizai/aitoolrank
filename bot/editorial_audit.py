"""Read-only review backlog for ToolPickIndex; no network or promotion of claims."""
import argparse
from collections import Counter
from datetime import date
import json
from pathlib import Path

try:
    from .build import published_records, https_link
    from .generate_pages import guide_tools
except ImportError:
    from build import published_records, https_link
    from generate_pages import guide_tools

ROOT = Path(__file__).resolve().parents[1]


def review_issue(raw, as_of, max_age):
    if not raw:
        return "missing review date"
    try:
        reviewed = date.fromisoformat(raw)
    except (ValueError, TypeError):
        return "invalid review date"
    age = (as_of - reviewed).days
    if age < 0:
        return "future review date"
    if age >= max_age:
        return f"review is {age} days old"
    return None


def text_present(value):
    return isinstance(value, str) and bool(value.strip())


def list_present(value):
    return isinstance(value, list) and bool(value) and all(text_present(x) for x in value)


def audit(records, guides, affiliates, release_queue, enrichment_queue,
          as_of, max_age=30):
    """Assess approved content only; pending feed/enrichment records are counts."""
    if max_age < 1:
        raise ValueError("max_age must be positive")
    tools = published_records(records, affiliates)
    guides = [guide for guide in guides if guide_tools(guide, tools)]
    tool_issues = {}
    guide_issues = {}
    category_counts = Counter()
    focused_coverage = set()
    for tool in tools:
        category_counts[tool["category"]] += 1
        issues = []
        review = review_issue(tool.get("editorial_reviewed"), as_of, max_age)
        if review:
            issues.append(review)
        if not https_link(tool.get("editorial_source")):
            issues.append("no valid editorial source")
        for field in ("use_case", "evaluation_tip"):
            if not text_present(tool.get(field)):
                issues.append(f"missing {field}")
        for field in ("features", "best_for"):
            if not list_present(tool.get(field)):
                issues.append(f"missing {field}")
        if tool.get("score") is not None:
            issues.append("verify benchmark evidence before retaining score")
        if issues:
            tool_issues[tool["id"]] = issues
    for guide in guides:
        issues = []
        review = review_issue(guide.get("reviewed"), as_of, max_age)
        if review:
            issues.append(review)
        sources = guide.get("sources")
        if (not isinstance(sources, list) or not sources or
                any(not isinstance(s, dict) or not text_present(s.get("label"))
                    or not https_link(s.get("url")) for s in sources)):
            issues.append("add direct official reference links")
        if "tool_ids" in guide:
            focused_coverage.update(t["id"] for t in guide_tools(guide, tools))
        if issues:
            guide_issues[guide["id"]] = issues
    counts = {
        "approved_tools": len(tools),
        "archived_listings": sum(t.get("lifecycle") == "archived" for t in tools),
        "publishable_guides": len(guides),
        "affiliate_listings": sum(bool(t.get("affiliate_url")) for t in tools),
        "pending_release_announcements": sum(x.get("status") == "pending" for x in release_queue),
        "pending_enrichment_suggestions": sum(x.get("review_status") == "pending" for x in enrichment_queue),
    }
    return {
        "as_of": as_of.isoformat(), "max_age_days": max_age, "counts": counts,
        "category_counts": dict(sorted(category_counts.items())),
        "tool_issues": dict(sorted(tool_issues.items())),
        "guide_issues": dict(sorted(guide_issues.items())),
        "no_focused_guide": sorted(t["id"] for t in tools if t["id"] not in focused_coverage),
    }


def safe_text(value):
    # Keep stored text as literal Markdown, not HTML, links or formatting.
    result = str(value).replace("\\", "\\\\")
    for char in "`*_{}[]<>|!#":
        result = result.replace(char, "\\" + char)
    return " ".join(result.split())


def format_markdown(report):
    counts = report["counts"]
    out = [
        "# ToolPickIndex editorial audit",
        f"Catalog snapshot: {report['as_of']} | review threshold: {report['max_age_days']} days",
        "",
        "Read-only metadata checks. These are review priorities, not verified inaccuracies, "
        "hands-on test results, traffic, or earnings. Pending announcements are not new tools. "
        "Nothing has been approved or automatically published by this audit.",
        "",
        "| Metric | Count |", "|---|---:|",
    ]
    out += [f"| {key.replace('_', ' ')} | {value} |" for key, value in counts.items()]
    out += ["", "## Editorial backlog"]
    for title, items in (("Approved tool profiles", report["tool_issues"]),
                         ("Publishable guides", report["guide_issues"])):
        out += ["", f"### {title} needing review ({len(items)})"]
        out += [f"- `{safe_text(slug)}`: {safe_text('; '.join(issues))}"
                for slug, issues in items.items()] or ["- None flagged."]
    out += ["", f"### Tools without a focused guide ({len(report['no_focused_guide'])})"]
    out += [f"- `{safe_text(slug)}`" for slug in report["no_focused_guide"]] or ["- None."]
    out += ["", "## Category coverage", "", "| Category | Approved tools |", "|---|---:|"]
    out += [f"| {safe_text(name)} | {count} |" for name, count in report["category_counts"].items()]
    out += ["", "Recheck flagged facts using official provider documentation before changing dates, "
            "features, prices, rankings, or affiliate links. Do not use the review queue as evidence."]
    return "\n".join(out) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--as-of", type=date.fromisoformat, default=date.today())
    parser.add_argument("--max-age-days", type=int, default=30)
    parser.add_argument("--json", action="store_true", help="Emit structured report instead of Markdown")
    args = parser.parse_args()
    if args.max_age_days < 1:
        parser.error("--max-age-days must be positive")

    def read(name):
        return json.loads((ROOT / "data" / f"{name}.json").read_text(encoding="utf-8"))

    report = audit(read("tools"), read("guides"), read("affiliate_links"),
                   read("review_queue"), read("enrichment_queue"), args.as_of, args.max_age_days)
    print(json.dumps(report, indent=2) if args.json else format_markdown(report), end="\n" if args.json else "")


if __name__ == "__main__":
    main()
