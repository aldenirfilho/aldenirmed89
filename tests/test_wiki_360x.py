"""Regressão documental e descoberta SEO da WIKI 360X (sem publicação externa)."""
import json
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree as ET
from urllib.parse import urljoin

from scripts_admin import build_public_site as builder

ROOT = Path(__file__).resolve().parents[1]
PT = "ecossistema/wiki-360x/index.html"
EN = "ecossistema/wiki-360x/en/index.html"
PT_URL = builder.PUBLIC_BASE_URL + "ecossistema/wiki-360x/"
EN_URL = PT_URL + "en/"
SECTION_IDS = {"realmetaverso", "aldenirmed", "evidencias", "descoberta", "wikipedia"}


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.lang = ""
        self.canonical = ""
        self.alternates = {}
        self.anchors = set()
        self.links = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang", "")
        if "id" in a:
            self.anchors.add(a["id"])
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical = a.get("href", "")
        if tag == "link" and a.get("rel") == "alternate":
            self.alternates[a.get("hreflang")] = a.get("href")
        if tag == "a" and "href" in a:
            self.links.append(a["href"])


class Wiki360x(unittest.TestCase):
    def test_pages_have_reciprocal_locales_and_all_five_fronts(self):
        for path, lang, url, alternate in [(PT, "pt-BR", PT_URL, EN_URL), (EN, "en", EN_URL, PT_URL)]:
            parsed = Page((ROOT / path).read_text(encoding="utf-8"))
            self.assertEqual(parsed.lang, lang)
            self.assertEqual(parsed.canonical, url)
            self.assertEqual(parsed.alternates, {"pt-BR": PT_URL, "en": EN_URL, "x-default": PT_URL})
            self.assertTrue(SECTION_IDS <= parsed.anchors)
            self.assertIn(alternate, [urljoin(url, link) for link in parsed.links])
            self.assertTrue({link[1:] for link in parsed.links if link.startswith("#")} <= parsed.anchors)
            self.assertIn("https://aldenirfilho.github.io/NEXUS-BRASIL/", parsed.links)
            self.assertIn(builder.PUBLIC_BASE_URL + "sitemap.xml", parsed.links)
            self.assertIn("https://pt.wikipedia.org/wiki/Wikip%C3%A9dia:Crit%C3%A9rios_de_notoriedade", parsed.links)

    def test_manifest_feeds_canonical_sitemap_and_navigation(self):
        manifest = json.loads((ROOT / "data/site_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["canonicalRoutes"]["wiki_360x"], PT)
        self.assertEqual(manifest["canonicalRoutes"]["wiki_360x_en"], EN)
        for source in ["ecossistema/index.html", "ecossistema/realmetaverso/index.html"]:
            url = builder.PUBLIC_BASE_URL + source
            parsed = Page((ROOT / source).read_text(encoding="utf-8"))
            self.assertIn(PT_URL, [urljoin(url, link) for link in parsed.links])
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            (site / "index.html").write_text("<html><title>AldenirMed89</title></html>", encoding="utf-8")
            for rel in [PT, EN]:
                target = site / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes((ROOT / rel).read_bytes())
            builder.write_search_discovery(ROOT, site)
            ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
            urls = {e.text for e in ET.parse(site / "sitemap.xml").findall("s:url/s:loc", ns)}
            self.assertIn(PT_URL, urls)
            self.assertIn(EN_URL, urls)
            self.assertIn(PT_URL, (site / "mapa-do-site.html").read_text(encoding="utf-8"))
