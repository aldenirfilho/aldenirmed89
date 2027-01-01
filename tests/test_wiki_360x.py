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
PT_URL = builder.PUBLIC_BASE_URL + "ecossistema/wiki-360x/"
LOCALES = {"pt-BR": "", "en": "en/", "ar": "ar/", "zh-Hans": "zh/", "es": "es/", "fr": "fr/"}
ALTERNATES = {lang: PT_URL + slug for lang, slug in LOCALES.items()}
ALTERNATES["x-default"] = PT_URL
REAL_BASE = "https://aldenirfilho.github.io/realmetaverso/"
NEXUS_URL = "https://aldenirfilho.github.io/NEXUS-360-X-IA/"
TRANSLATIONS = {
    "pt-BR": "Não é um verbete da Wikipédia",
    "en": "This is not a Wikipedia article",
    "ar": "هذه ليست مقالة في ويكيبيديا",
    "zh-Hans": "这不是维基百科条目",
    "es": "Esto no es un artículo de Wikipedia",
    "fr": "Ceci n’est pas un article de Wikipédia",
}

def page_path(slug):
    return "ecossistema/wiki-360x/" + slug + "index.html"

SECTION_IDS = {"realmetaverso", "aldenirmed", "evidencias", "descoberta", "wikipedia"}


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.lang = ""
        self.direction = ""
        self.locale_links = {}
        self.current_locale = ""
        self.canonical = ""
        self.alternates = {}
        self.anchors = set()
        self.links = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang", "")
            self.direction = a.get("dir", "ltr")
        if "id" in a:
            self.anchors.add(a["id"])
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical = a.get("href", "")
        if tag == "link" and a.get("rel") == "alternate":
            self.alternates[a.get("hreflang")] = a.get("href")
        if tag == "a" and "href" in a:
            self.links.append(a["href"])
            if "lang" in a:
                self.locale_links[a["lang"]] = a["href"]
                if a.get("aria-current") == "page":
                    self.current_locale = a["lang"]


class Wiki360x(unittest.TestCase):
    def test_pages_have_reciprocal_locales_and_all_five_fronts(self):
        for lang, slug in LOCALES.items():
            with self.subTest(lang=lang):
                path = page_path(slug)
                html = (ROOT / path).read_text(encoding="utf-8")
                parsed = Page(html)
                self.assertIn(TRANSLATIONS[lang], html)
                self.assertEqual(parsed.lang, lang)
                self.assertEqual(parsed.direction, "rtl" if lang == "ar" else "ltr")
                self.assertEqual(parsed.canonical, ALTERNATES[lang])
                self.assertEqual(parsed.alternates, ALTERNATES)
                self.assertEqual(parsed.locale_links, {l: PT_URL + s for l, s in LOCALES.items()})
                self.assertEqual(parsed.current_locale, lang)
                self.assertTrue(SECTION_IDS <= parsed.anchors)
                self.assertTrue({link[1:] for link in parsed.links if link.startswith("#")} <= parsed.anchors)
                self.assertIn(REAL_BASE + slug + "wiki/", parsed.links)
                self.assertIn(NEXUS_URL, parsed.links)
                self.assertIn("https://aldenirfilho.github.io/NEXUS-BRASIL/", parsed.links)
                self.assertIn(builder.PUBLIC_BASE_URL + "sitemap.xml", parsed.links)
                self.assertIn("https://pt.wikipedia.org/wiki/Wikip%C3%A9dia:Crit%C3%A9rios_de_notoriedade", parsed.links)

    def test_manifest_feeds_canonical_sitemap_and_navigation(self):
        manifest = json.loads((ROOT / "data/site_manifest.json").read_text(encoding="utf-8"))
        for slug in LOCALES.values():
            key = "wiki_360x" + ("_" + slug.strip("/") if slug else "")
            self.assertEqual(manifest["canonicalRoutes"][key], page_path(slug))
        for source in ["ecossistema/index.html", "ecossistema/realmetaverso/index.html"]:
            url = builder.PUBLIC_BASE_URL + source
            parsed = Page((ROOT / source).read_text(encoding="utf-8"))
            self.assertIn(PT_URL, [urljoin(url, link) for link in parsed.links])
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            (site / "index.html").write_text("<html><title>AldenirMed89</title></html>", encoding="utf-8")
            for rel in map(page_path, LOCALES.values()):
                target = site / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes((ROOT / rel).read_bytes())
            builder.write_search_discovery(ROOT, site)
            ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
            urls = {e.text for e in ET.parse(site / "sitemap.xml").findall("s:url/s:loc", ns)}
            self.assertTrue(set(ALTERNATES.values()) <= urls)
            index = (site / "mapa-do-site.html").read_text(encoding="utf-8")
            for url in set(ALTERNATES.values()):
                self.assertIn(url, index)
