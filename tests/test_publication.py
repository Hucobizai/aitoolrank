"""Regression checks for the published catalog and generated HTML."""
import copy
import json
import unittest
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree

from bot.build import approved_records
from bot.generate_pages import BASE_URL, generate_page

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
        expected = approved_records(DATA)
        for path in ('site/tools.json', 'docs/tools.json'):
            self.assertEqual(json.loads((ROOT / path).read_text(encoding='utf-8')), expected)

    def test_pages_sitemap_and_noscript_links(self):
        approved = approved_records(DATA)
        root = ROOT / 'docs'
        expected_ids = {tool['id'] for tool in approved}
        self.assertEqual({p.parent.name for p in (root / 'tools').glob('*/index.html')}, expected_ids)
        urls = {BASE_URL + '/'}
        for tool in approved:
            slug = tool['id']
            url = f'{BASE_URL}/tools/{slug}/'
            urls.add(url)
            path = root / 'tools' / slug / 'index.html'
            generated = generate_page(tool)
            self.assertEqual(path.read_text(encoding='utf-8'), generated, slug)
            self.assertEqual(PageLinks(generated).canonicals, [url], slug)
        tree = ElementTree.parse(root / 'sitemap.xml')
        self.assertEqual({el.text for el in tree.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}, urls)
        homepage = PageLinks((root / 'index.html').read_text(encoding='utf-8'))
        self.assertEqual(homepage.canonicals, [BASE_URL + '/'])
        self.assertTrue({f'tools/{slug}/' for slug in expected_ids}.issubset(homepage.links))

    def test_unsafe_public_links_rejected(self):
        for bad in ('javascript:alert(1)', 'http://example.com', 'https://user:secret@example.com', 'https://example.com:8080/'):
            record = copy.deepcopy(approved_records(DATA)[0])
            record['url'] = bad
            with self.subTest(url=bad), self.assertRaises(ValueError):
                approved_records([record])

    def test_pending_record_not_published(self):
        record = copy.deepcopy(approved_records(DATA)[0])
        record['status'] = 'pending'
        self.assertEqual(approved_records([record]), [])
