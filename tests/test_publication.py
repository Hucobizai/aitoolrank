"""Regression checks for the published catalog and generated HTML."""
import copy
import hashlib
import json
import unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree
from urllib.parse import urlsplit

from bot.build import approved_records, published_records, load_published_records
from bot.generate_pages import BASE_URL, generate_page, generate_guide, load_guides, guide_tools

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / 'data/tools.json').read_text(encoding='utf-8'))


class PageLinks(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.canonicals = []
        self.links = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'link' and attrs.get('rel') == 'canonical':
            self.canonicals.append(attrs.get('href'))
        if tag == 'a':
            self.links.append(attrs.get('href'))


class TestPublication(unittest.TestCase):
    def test_public_catalog_matches_approved_source(self):
        expected = load_published_records()
        for path in ('site/tools.json', 'docs/tools.json'):
            self.assertEqual(json.loads((ROOT / path).read_text(encoding='utf-8')), expected)

    def test_pages_sitemap_and_noscript_links(self):
        approved = load_published_records()
        root = ROOT / 'docs'
        guides = [g for g in load_guides() if guide_tools(g, approved)]
        expected_ids = {tool['id'] for tool in approved}
        self.assertEqual({p.parent.name for p in (root / 'tools').glob('*/index.html')}, expected_ids)
        urls = {BASE_URL + '/', BASE_URL + '/policy/'}
        for tool in approved:
            slug = tool['id']
            url = f'{BASE_URL}/tools/{slug}/'
            urls.add(url)
            path = root / 'tools' / slug / 'index.html'
            generated = generate_page(tool, approved, guides)
            self.assertEqual(path.read_text(encoding='utf-8'), generated, slug)
            self.assertEqual(PageLinks(generated).canonicals, [url], slug)
            for guide in guides:
                if tool["id"] in {t["id"] for t in guide_tools(guide, approved)}:
                    self.assertIn(f'../../guides/{guide["id"]}/', PageLinks(generated).links)
            for alternative in approved:
                if alternative["id"] != slug and alternative["category"] == tool["category"]:
                    self.assertIn(f'../{alternative["id"]}/', PageLinks(generated).links)
        self.assertEqual({p.parent.name for p in (root / 'guides').glob('*/index.html')}, {g['id'] for g in guides})
        for guide in guides:
            slug = guide["id"]
            url = f'{BASE_URL}/guides/{slug}/'
            urls.add(url)
            generated = generate_guide(guide, approved, guides)
            self.assertEqual((root / 'guides' / slug / 'index.html').read_text(encoding='utf-8'), generated)
            links = PageLinks(generated)
            self.assertEqual(links.canonicals, [url])
            expected = {f'../../tools/{tool["id"]}/' for tool in guide_tools(guide, approved)}
            actual = {href for href in links.links if href and href.startswith('../../tools/')}
            self.assertEqual(actual, expected)
        tree = ElementTree.parse(root / 'sitemap.xml')
        self.assertEqual({el.text for el in tree.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}, urls)
        homepage_text = (root / 'index.html').read_text(encoding='utf-8')
        version = hashlib.sha256((root / 'app.js').read_bytes() + (root / 'tools.json').read_bytes()).hexdigest()[:16]
        self.assertIn(f'src="app.js?v={version}"', homepage_text)
        homepage = PageLinks(homepage_text)
        self.assertEqual(homepage.canonicals, [BASE_URL + '/'])
        policy = (root / 'policy' / 'index.html').read_text(encoding='utf-8')
        self.assertEqual(PageLinks(policy).canonicals, [BASE_URL + '/policy/'])
        self.assertIn('policy/', homepage.links)
        self.assertTrue({f'tools/{slug}/' for slug in expected_ids}.issubset(homepage.links))
        self.assertTrue({f'guides/{guide["id"]}/' for guide in guides}.issubset(homepage.links))

    def test_focused_guides_require_all_approved_tools(self):
        approved = load_published_records()
        focused = [g for g in load_guides() if "tool_ids" in g]
        self.assertGreaterEqual(len(focused), 14)
        for guide in focused:
            selected = guide_tools(guide, approved)
            self.assertEqual([t["id"] for t in selected], guide["tool_ids"])
            removed = [t for t in approved if t["id"] != guide["tool_ids"][0]]
            self.assertEqual(guide_tools(guide, removed), [])
            output = generate_guide(guide, approved)
            self.assertIn("No hands-on test is claimed", output)
            for tool in selected:
                self.assertIn(tool.get("pricing_url") or tool["url"], output)

    def test_workflow_guides_publish_verified_source_links_and_disclosures(self):
        approved = load_published_records()
        guide_map = {g["id"]: g for g in load_guides()}
        for slug, affiliate in (
            ("repurpose-webinar-into-social-clips", "opusclip"),
            ("website-faq-chatbot-small-business", "botpress"),
        ):
            guide = guide_map[slug]
            self.assertGreaterEqual(len(guide["sections"]), 5)
            self.assertGreaterEqual(len(guide["sources"]), 3)
            rendered = generate_guide(guide, approved)
            links = PageLinks(rendered)
            for source in guide["sources"]:
                self.assertIn(source["url"], links.links)
            tool = next(t for t in approved if t["id"] == affiliate)
            self.assertIn(tool["affiliate_url"], links.links)
            self.assertIn(tool["url"] if tool.get("editorial_source") is None else tool["editorial_source"], links.links)
            self.assertIn("we may earn a commission", rendered)
            self.assertIn("No hands-on test is claimed", rendered)

    def test_research_guides_include_primary_references_without_unapproved_referrals(self):
        approved = load_published_records()
        by_slug = {g["id"]: g for g in load_guides()}
        for slug in ("find-research-papers-citation-mapping",
                     "compare-documents-with-ai", "compare-ai-deep-research-tools"):
            guide = by_slug[slug]
            self.assertGreaterEqual(len(guide["sections"]), 5)
            self.assertGreaterEqual(len(guide["sources"]), 3)
            output = generate_guide(guide, approved)
            links = PageLinks(output).links
            for source in guide["sources"]:
                self.assertIn(source["url"], links)
            self.assertIn("No hands-on test is claimed", output)
            self.assertNotIn('rel="sponsored', output)
        by_id = {tool["id"]: tool for tool in approved}
        for slug in ("semantic-scholar", "researchrabbit", "litmaps", "scite"):
            tool = by_id[slug]
            self.assertIsNone(tool["score"])
            self.assertNotIn("affiliate_url", tool)
            self.assertTrue(tool["editorial_source"].startswith("https://"))

    def test_archived_tool_is_marked_for_legacy_use_and_not_new_faq_project(self):
        approved = load_published_records()
        flowise = next(t for t in approved if t["id"] == "flowise")
        self.assertEqual(flowise["lifecycle"], "archived")
        page = generate_page(flowise, approved, load_guides())
        self.assertIn("Archived visual builder", page)
        self.assertIn("View project lifecycle notice", page)
        self.assertNotIn("View official pricing ↗", page)
        guides = {g["id"]: g for g in load_guides()}
        faq = guides["website-faq-chatbot-small-business"]
        self.assertNotIn("flowise", faq["tool_ids"])
        guide = generate_guide(guides["visual-ai-agent-builders"], approved)
        self.assertIn("Legacy only", guide)
        self.assertIn("Read lifecycle notice", guide)
        self.assertIn("https://github.com/FlowiseAI/Flowise/discussions/6727", guide)
        for slug in ("opusclip-vs-descript-vs-capcut", "elevenlabs-vs-murf-vs-speechify", "visual-ai-agent-builders"):
            self.assertGreaterEqual(len(guides[slug]["sources"]), 3)
        invalid = copy.deepcopy(flowise)
        invalid["lifecycle"] = "nonexistent"
        with self.assertRaisesRegex(ValueError, "Invalid lifecycle"):
            approved_records([invalid])

    def test_cursor_rename_preserves_existing_urls_and_guide_references(self):
        approved = load_published_records()
        tool = next(t for t in approved if t["id"] == "cursor")
        self.assertEqual(tool["name"], "Grok Build (formerly Cursor)")
        self.assertEqual(tool["url"], "https://grok.com/product/build")
        self.assertNotEqual(tool.get("lifecycle"), "archived")
        guides = {g["id"]: g for g in load_guides()}
        guide = guides["cursor-vs-github-copilot"]
        self.assertIn("Grok Build", guide["title"])
        self.assertIn("cursor", guide["tool_ids"])
        page = generate_page(tool, approved, list(guides.values()))
        self.assertIn(f'{BASE_URL}/tools/cursor/', page)
        self.assertIn("https://grok.com/news/cursor-is-now-grok-build", page)
        rendered = generate_guide(guide, approved)
        self.assertIn(f'{BASE_URL}/guides/cursor-vs-github-copilot/', rendered)
        self.assertIn("https://grok.com/news/cursor-is-now-grok-build", rendered)
        new_guide = guides["aider-vs-cline-vs-continue"]
        self.assertEqual(new_guide["tool_ids"], ["aider", "cline", "continue"])
        self.assertGreaterEqual(len(new_guide["sources"]), 3)

    def test_unsafe_guide_source_rejected(self):
        guide = copy.deepcopy(next(g for g in load_guides() if g.get("sources")))
        for bad in ("javascript:alert(1)", "http://example.com", "https://user:secret@example.com"):
            guide["sources"][0]["url"] = bad
            with TemporaryDirectory() as root:
                path = Path(root) / "data" / "guides.json"
                path.parent.mkdir()
                path.write_text(json.dumps([guide]), encoding="utf-8")
                with patch("bot.generate_pages.ROOT", Path(root)):
                    with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "Invalid guide sources"):
                        load_guides()

    def test_all_internal_links_resolve(self):
        root = ROOT / 'docs'
        for page in root.rglob('index.html'):
            for href in PageLinks(page.read_text(encoding='utf-8')).links:
                if not href:
                    continue
                link = urlsplit(href)
                if link.scheme or link.netloc or not link.path:
                    continue
                target = (page.parent / link.path).resolve()
                self.assertTrue(target.is_relative_to(root.resolve()), href)
                if target.is_dir():
                    target = target / 'index.html'
                self.assertTrue(target.is_file(), f'{page}: {href}')

    def test_unsafe_public_links_rejected(self):
        for bad in ('javascript:alert(1)', 'http://example.com', 'https://user:secret@example.com', 'https://example.com:8080/'):
            record = copy.deepcopy(approved_records(DATA)[0])
            record['url'] = bad
            with self.subTest(url=bad), self.assertRaises(ValueError):
                approved_records([record])
            record = copy.deepcopy(approved_records(DATA)[0])
            record['editorial_source'] = bad
            with self.subTest(source=bad), self.assertRaises(ValueError):
                approved_records([record])

    def test_manual_affiliate_gate_and_disclosures(self):
        records = copy.deepcopy(DATA)
        raw = approved_records(records)
        slug = raw[0]["id"]
        sample = {"id": slug, "status": "approved", "url": "https://partner.example.com/ref/test",
                  "verified_host": "partner.example.com", "program_url": "https://example.com/affiliate",
                  "approved_on": "2026-12-18"}
        joined = published_records(records, [sample])
        self.assertEqual([t["id"] for t in joined], [t["id"] for t in raw])
        self.assertEqual(joined[0]["url"], raw[0]["url"])
        self.assertEqual(joined[0]["affiliate_url"], sample["url"])
        self.assertNotIn("affiliate_url", raw[0])
        available_guides = [g for g in load_guides() if guide_tools(g, joined)]
        detail = generate_page(joined[0], joined, available_guides)
        self.assertIn(sample["url"], detail)
        self.assertIn(raw[0]["url"], detail)
        self.assertIn('rel="sponsored nofollow noopener noreferrer"', detail)
        self.assertIn("we may earn a commission if you purchase through this link", detail)
        guide = next(g for g in available_guides if joined[0] in guide_tools(g, joined))
        self.assertIn(sample["url"], generate_guide(guide, joined, available_guides))
        self.assertEqual(published_records(records, [{"id": slug, "status": "disabled"}]), raw)
        for bad in ("javascript:alert(1)", "http://partner.example.com/ref/test",
                    "https://partner.example.com.evil.example/ref/test", "https://fake@partner.example.com/ref/test"):
            invalid = dict(sample, url=bad)
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                published_records(records, [invalid])
        for invalid in (dict(sample, status="pending"), dict(sample, approved_on=""),
                        dict(sample, id="not-a-tool")):
            with self.assertRaises(ValueError):
                published_records(records, [invalid])
        with self.assertRaises(ValueError):
            published_records(records, [sample, sample])
        pending = copy.deepcopy(records)
        next(t for t in pending if t["id"] == slug)["status"] = "pending"
        self.assertFalse(any(t.get("affiliate_url") for t in published_records(pending, [sample])))
        records[0]["affiliate_url"] = sample["url"]
        with self.assertRaises(ValueError):
            published_records(records, [])

    def test_pending_record_not_published(self):
        record = copy.deepcopy(approved_records(DATA)[0])
        record['status'] = 'pending'
        self.assertEqual(approved_records([record]), [])
