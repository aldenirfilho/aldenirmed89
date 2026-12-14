"""Seção Ciência Aberta 360X: busca de artigos grátis e legais por DOI."""

from __future__ import annotations

import importlib.util
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = (ROOT / "ciencia-aberta/index.html").read_text(encoding="utf-8")
HOME = (ROOT / "index.html").read_text(encoding="utf-8")


class CienciaAbertaTest(unittest.TestCase):
    def test_page_uses_only_legal_sources(self):
        lowered = PAGE.lower()
        for banned in ("sci-hub", "scihub", "libgen", "library genesis", "z-library"):
            self.assertNotIn(banned, lowered)
        for host in ("api.crossref.org", "ebi.ac.uk/europepmc", "api.unpaywall.org",
                     "scielo.org", "pmc.ncbi.nlm.nih.gov", "doaj.org",
                     "periodicos.capes.gov.br", "bvsalud.org"):
            self.assertIn(host, PAGE)

    def test_unpaywall_email_is_not_personal(self):
        match = re.search(r"const UNPAYWALL_EMAIL='([^']*)'", PAGE)
        self.assertIsNotNone(match)
        self.assertNotIn("gmail.com", match.group(1).lower())

    def test_api_data_never_goes_to_innerhtml(self):
        self.assertNotIn("innerHTML", PAGE)
        self.assertIn("textContent", PAGE)

    def test_home_and_routes_point_to_page(self):
        self.assertIn('href="ciencia-aberta/index.html"', HOME)
        manifest = json.loads((ROOT / "data/site_manifest.json").read_text(encoding="utf-8"))
        self.assertIn("ciencia-aberta/index.html", json.dumps(manifest))

    def test_public_build_and_registry_include_page(self):
        spec = importlib.util.spec_from_file_location(
            "build_public_site", ROOT / "scripts_admin/build_public_site.py"
        )
        builder = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(builder)
        self.assertIn("ciencia-aberta", builder.OPTIONAL)
        registry = json.loads((ROOT / "data/editorial/registry.json").read_text(encoding="utf-8"))
        item = next(i for i in registry["items"] if i["id"] == "release-ciencia-aberta-360x-2026-12-14")
        self.assertTrue(item["ownerApproval"])
        self.assertIn("ciencia-aberta/index.html", item["paths"])


if __name__ == "__main__":
    unittest.main()
