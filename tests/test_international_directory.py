"""Regression checks for the matched international directories."""
import json
import shutil
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree

from scripts_admin.build_international_directory import BASE, ROOT, ROUTES, render
from scripts_admin.build_public_site import (
    link_international_directories, write_search_discovery, OPTIONAL,
)

class Tags(HTMLParser):
    def __init__(self, document):
        super().__init__()
        self.tags = []
        self.feed(document)
    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

class InternationalDirectoryTests(unittest.TestCase):
    def test_translations_and_resource_parity(self):
        base_links = None
        expected_alternates = {(lang, BASE+route) for route,lang,_ in ROUTES.values()}
        expected_alternates.add(("x-default", BASE+"en/global/"))
        for code, (route,lang,_) in ROUTES.items():
            with self.subTest(code=code):
                locale = json.loads((ROOT/"scripts_admin/international_directory"/f"{code}.json").read_text(encoding="utf-8"))
                path = ROOT/route/"index.html"
                document = path.read_text(encoding="utf-8")
                self.assertEqual(document, render(code, locale))
                self.assertEqual(locale["lang"], lang)
                self.assertEqual(locale["dir"], "rtl" if code=="ar" else "ltr")
                tags = Tags(document).tags
                self.assertIn(("html", {"lang": lang, "dir": locale["dir"]}),tags)
                self.assertEqual({(a.get("hreflang"),a.get("href")) for t,a in tags if t=="link" and a.get("rel")=="alternate"}, expected_alternates)
                self.assertEqual([a.get("href") for t,a in tags if t=="link" and a.get("rel")=="canonical"], [BASE+route])
                self.assertEqual(len(locale["sections"]),6)
                resources=[(link["href"],link["language"]) for sec in locale["sections"] for link in sec["links"]]
                self.assertEqual(len(resources),48)
                self.assertEqual(len(set(resources)),48)
                if base_links is None: base_links = resources
                self.assertEqual(base_links,resources)
                card_links=[(a["href"],a["hreflang"]) for t,a in tags if t=="a" and a.get("class")=="card"]
                self.assertEqual(card_links, [("../"*route.count("/")+href, language) for href,language in resources])
                # Actual resource paths are checked against the source on the CI checkout.
                if (ROOT/"README.md").is_file():
                    for href,language in resources:
                        target = ROOT/href
                        self.assertTrue((target/"index.html" if href.endswith("/") else target).is_file(),href)

    def test_public_discovery_and_navigation(self):
        self.assertIn("zh", OPTIONAL)
        self.assertIn("ar", OPTIONAL)
        with tempfile.TemporaryDirectory() as temp:
            site=Path(temp)
            for route,_,_ in ROUTES.values():
                dest=site/route/"index.html"
                dest.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(ROOT/route/"index.html",dest)
            for path,lang in (("index.html","pt-BR"),("en/index.html","en")):
                (site/path).write_text(f'<html lang="{lang}"><head><title>Home</title></head><body><main>Home</main></body></html>',encoding="utf-8")
            write_search_discovery(ROOT,site)
            sitemap = ElementTree.parse(site/"sitemap.xml")
            urls={v.text for v in sitemap.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")}
            for route,_,_ in ROUTES.values(): self.assertIn(BASE+route,urls)
            self.assertEqual(link_international_directories(site),2)
            self.assertEqual(link_international_directories(site),0)
            for path in ("index.html","en/index.html"):
                doc=(site/path).read_text(encoding="utf-8")
                for route,lang,_ in ROUTES.values():
                    self.assertIn(f'href="/aldenirmed89/{route}" lang="{lang}" hreflang="{lang}"',doc)
                self.assertEqual(doc.count("aldenirmed-international-directory:v1"),1)

if __name__=="__main__":
    unittest.main()
