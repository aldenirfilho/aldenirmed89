"""Seções Realmetaverso e Mensagens que Importam: home, páginas, rotas e registro."""

import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOME = (ROOT / "index.html").read_text(encoding="utf-8")
RMV_URL = "https://aldenirfilho.github.io/realmetaverso/"
MQI_URL = "https://claude.ai/artifact/MZAFUYCuQEQy7oSHcEsCFE"
PAGES = {
    "realmetaverso": ("ecossistema/realmetaverso/index.html", RMV_URL),
    "mensagens-que-importam": ("ecossistema/mensagens-que-importam/index.html", MQI_URL),
}


class SecoesRealmetaversoMensagensTest(unittest.TestCase):
    def test_home_has_sections_nav_and_footer(self):
        for anchor, (path, url) in PAGES.items():
            self.assertIn(f'<section id="{anchor}"', HOME)
            folder = path.rsplit("/", 1)[0] + "/"
            self.assertGreaterEqual(HOME.count(f'href="{folder}"'), 3, folder)
            self.assertIn(f'href="{url}"', HOME)
        order = [HOME.index('id="neurodiversidade-tdah"'), HOME.index('id="realmetaverso"'),
                 HOME.index('id="mensagens-que-importam"'), HOME.index('id="auditoria-uti"')]
        self.assertEqual(order, sorted(order))

    def test_pages_link_their_sites_and_each_other(self):
        for anchor, (path, url) in PAGES.items():
            page = (ROOT / path).read_text(encoding="utf-8")
            self.assertIn('lang="pt-BR"', page)
            self.assertIn(f'href="{url}"', page)
            self.assertIn(f'href="../../index.html#{anchor}"', page)
            other = "mensagens-que-importam" if anchor == "realmetaverso" else "realmetaverso"
            self.assertIn(f'href="../{other}/"', page)
            for chunk in page.split('target="_blank"')[1:]:
                self.assertTrue(chunk.lstrip().startswith('rel="noopener noreferrer"'))

    def test_manifest_routes(self):
        manifest = json.loads((ROOT / "data/site_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["canonicalRoutes"]["realmetaverso"], PAGES["realmetaverso"][0])
        self.assertEqual(manifest["canonicalRoutes"]["mensagens_que_importam"], PAGES["mensagens-que-importam"][0])

    def test_registry_hashes_match(self):
        registry = json.loads((ROOT / "data/editorial/registry.json").read_text(encoding="utf-8"))
        item = next(i for i in registry["items"] if i["id"] == "secoes-realmetaverso-mensagens-que-importam-2026-12-09")
        self.assertEqual(item["classification"], "public-approved")
        for evidence in item["assetEvidence"]:
            digest = hashlib.sha256((ROOT / evidence["path"]).read_bytes()).hexdigest()
            self.assertEqual(digest, evidence["sha256"], evidence["path"])


if __name__ == "__main__":
    unittest.main()
