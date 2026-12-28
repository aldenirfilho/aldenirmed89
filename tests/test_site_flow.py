"""Guia da home e continuidade entre as páginas internas."""

from __future__ import annotations

import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts_admin"))

import build_public_site as builder  # noqa: E402

PAGE = '<!doctype html><html lang="pt-BR"><head><title>t</title></head><body class="x"><h1>t</h1>{}</body></html>'


class PageGuideTests(unittest.TestCase):
    def test_every_guide_link_has_a_section_in_page_order(self) -> None:
        for home in ("index.html", "en/index.html"):
            with self.subTest(home=home):
                html = (ROOT / home).read_text(encoding="utf-8")
                guide = re.search(r'<nav class="page-guide".*?</nav>', html, re.S)
                self.assertIsNotNone(guide)
                anchors = re.findall(r'href="#([^"]+)"', guide.group(0))
                self.assertGreaterEqual(len(anchors), 15)
                after = html[guide.end():]
                positions = [after.find(f'id="{anchor}"') for anchor in anchors]
                self.assertNotIn(-1, positions)
                self.assertEqual(positions, sorted(positions))

    def test_home_layer_is_linked_and_precached(self) -> None:
        worker = (ROOT / "sw.js").read_text(encoding="utf-8")
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        for asset in ("assets/home-fluida.css", "assets/home-fluida.js"):
            self.assertTrue((ROOT / asset).is_file())
            self.assertIn(asset, html)
            self.assertIn(f'"./{asset}"', worker)


class SiteFlowInjectionTests(unittest.TestCase):
    def build(self, pages: dict[str, str]) -> tuple[Path, tuple[int, int]]:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        site = Path(folder.name)
        for relative, body in pages.items():
            path = site / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(PAGE.format(body), encoding="utf-8")
        return site, builder.inject_site_flow(site)

    def test_trail_only_where_there_is_no_way_home(self) -> None:
        site, counts = self.build({
            "index.html": "",
            "01_UpDown_Hub/content/tema.html": '<a href="#fim">fim</a>',
            "questoes/index.html": '<a href="../index.html">Início</a>',
            "apps/codice/index.html": "",
        })
        self.assertEqual(counts, (3, 1))
        trail = (site / "01_UpDown_Hub/content/tema.html").read_text(encoding="utf-8")
        self.assertIn('<body class="x">\n<nav class="sf-trail"', trail)
        self.assertIn('href="../../index.html"', trail)
        self.assertIn('href="../../01_UpDown_Hub/index.html"', trail)
        self.assertIn('src="../../assets/site-flow/site-flow.js"', trail)
        self.assertNotIn("sf-trail", (site / "questoes/index.html").read_text(encoding="utf-8"))
        self.assertNotIn("sf-trail", (site / "apps/codice/index.html").read_text(encoding="utf-8"))
        self.assertNotIn("site-flow", (site / "index.html").read_text(encoding="utf-8"))

    def test_injection_runs_once(self) -> None:
        site, _ = self.build({"a.html": ""})
        self.assertEqual(builder.inject_site_flow(site), (0, 0))

    def test_section_targets_exist(self) -> None:
        for _, label, target in builder.SITE_FLOW_SECTIONS:
            with self.subTest(section=label):
                self.assertTrue((ROOT / target.split("#")[0]).is_file())


class StrokeAnchorTests(unittest.TestCase):
    def test_anchors_used_by_the_map_exist_in_the_module(self) -> None:
        linked = set(re.findall(
            r"AVC_Agudo/avc\.html#([\w-]+)",
            (ROOT / "data/topics.json").read_text(encoding="utf-8"),
        ))
        module = (ROOT / "01_Modulos_Clinicos/AVC_Agudo/avc.js").read_text(encoding="utf-8")
        self.assertTrue(linked)
        for anchor in linked:
            self.assertIn(f"'{anchor}': [", module)


if __name__ == "__main__":
    unittest.main()
