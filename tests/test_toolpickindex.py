"""Deployment regression checks for the independently staged ToolPickIndex site."""
import json
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree

from bot.build_toolpickindex import ROOT, ORIGIN, OLD_ORIGIN, build


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.canonicals = []
        self.targets = []
        self.ids = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if tag == 'link' and attrs.get('rel') == 'canonical':
            self.canonicals.append(attrs['href'])
        elif tag in ('a', 'link', 'script') and ('href' in attrs or 'src' in attrs):
            self.targets.append(attrs.get('href') or attrs.get('src'))


class TestToolPickIndex(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = ROOT / 'dist'
        cls.original = {p: p.read_bytes() for p in (ROOT / 'docs').rglob('*') if p.is_file()}
        build(cls.out)
        cls.pages = list(cls.out.rglob('index.html'))

    def test_source_not_changed(self):
        self.assertTrue(all(p.read_bytes() == original for p, original in self.original.items()))

    def test_catalog_and_guides_preserved(self):
        self.assertEqual(json.loads((self.out / 'tools.json').read_text()), json.loads((ROOT / 'docs/tools.json').read_text()))
        self.assertEqual(len(self.pages), len(list((ROOT / 'docs').rglob('index.html'))))

    def test_canonical_sitemap_matches_every_index(self):
        expected = set()
        for p in self.pages:
            relative = p.relative_to(self.out).parent.as_posix()
            url = ORIGIN + '/' + (relative + '/' if relative != '.' else '')
            text = p.read_text()
            self.assertEqual(Page(text).canonicals, [url])
            self.assertNotIn(OLD_ORIGIN, text)
            self.assertNotIn('AI ToolRank', text)
            self.assertNotIn('google-site-verification', text)
            expected.add(url)
        actual = {e.text for e in ElementTree.parse(self.out / 'sitemap.xml').findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}
        self.assertEqual(actual, expected)
        self.assertIn(f'Sitemap: {ORIGIN}/sitemap.xml', (self.out / 'robots.txt').read_text())

    def test_all_internal_assets_links_and_fragments_resolve(self):
        for file in self.pages + [self.out / '404.html']:
            page = Page(file.read_text())
            self.assertEqual(len(page.ids), len(set(page.ids)), str(file))
            for href in page.targets:
                url = urlsplit(href)
                if url.netloc or url.scheme:
                    continue
                if not url.path:
                    target = file
                elif url.path.startswith('/'):
                    target = self.out / url.path.lstrip('/')
                else:
                    target = (file.parent / url.path).resolve()
                self.assertTrue(target.is_relative_to(self.out), href)
                if target.is_dir():
                    target = target / 'index.html'
                self.assertTrue(target.is_file(), f'{file}: {href}')
                if url.fragment:
                    self.assertIn(url.fragment, Page(target.read_text()).ids, f'{file}: {href}')

    def test_search_controls_and_js_ids_preserved(self):
        homepage = (self.out / 'index.html').read_text()
        ids = Page(homepage).ids
        for key in ('q', 'cat', 'cards', 'count', 'empty', 'finder', 'task', 'level', 'budget', 'recommendations', 'compare-a', 'compare-b', 'comparison'):
            self.assertIn(key, ids)
        self.assertLess(homepage.index('id="directory"'), homepage.index('id="q"'))
        self.assertLess(homepage.index('id="q"'), homepage.index('id="cards"'))
        self.assertEqual((self.out / 'app.js').read_bytes(), (ROOT / 'docs/app.js').read_bytes())
