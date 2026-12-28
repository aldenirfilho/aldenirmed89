"""Seções Realmetaverso e Mensagens que Importam: home, páginas, rotas e registro."""

import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOME = (ROOT / "index.html").read_text(encoding="utf-8")
RMV_URL = "https://aldenirfilho.github.io/realmetaverso/"
MQI_URL = "../../mensagens-que-importam/"
MQI_ARTIFACT = "https://claude.ai/artifact/MZAFUYCuQEQy7oSHcEsCFE"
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
        self.assertIn(f'href="{RMV_URL}"', HOME)
        self.assertIn('href="mensagens-que-importam/index.html"', HOME)
        order = [HOME.index('id="neurodiversidade-tdah"'), HOME.index('id="realmetaverso"'),
                 HOME.index('id="mensagens-que-importam"'), HOME.index('id="creditos-autor"')]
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

    def test_hosted_blog_is_self_contained(self):
        page = (ROOT / "mensagens-que-importam/index.html").read_text(encoding="utf-8")
        self.assertIn('lang="pt-BR"', page)
        self.assertIn('href="../index.html#mensagens-que-importam"', page)
        self.assertNotIn("/_blob/", page)
        import re
        pdfs = set(re.findall(r'"pdf/([A-Za-z0-9._-]+\.pdf)"', page))
        self.assertEqual(len(pdfs), 12)
        for name in pdfs:
            self.assertTrue((ROOT / "mensagens-que-importam/pdf" / name).is_file(), name)
        landing = (ROOT / PAGES["mensagens-que-importam"][0]).read_text(encoding="utf-8")
        self.assertIn(f'href="{MQI_ARTIFACT}"', landing)
        import importlib.util, sys
        spec = importlib.util.spec_from_file_location("bps", ROOT / "scripts_admin/build_public_site.py")
        mod = importlib.util.module_from_spec(spec); sys.modules["bps"] = mod; spec.loader.exec_module(mod)
        self.assertIn("mensagens-que-importam", mod.OPTIONAL)

    def test_manifest_routes(self):
        manifest = json.loads((ROOT / "data/site_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["canonicalRoutes"]["realmetaverso"], PAGES["realmetaverso"][0])
        self.assertEqual(manifest["canonicalRoutes"]["mensagens_que_importam"], PAGES["mensagens-que-importam"][0])

    def test_registry_hashes_match(self):
        registry = json.loads((ROOT / "data/editorial/registry.json").read_text(encoding="utf-8"))
        ids = ("secoes-realmetaverso-mensagens-que-importam-2026-12-09", "blog-mensagens-que-importam-2026-12-09")
        evidences = [e for i in registry["items"] if i["id"] in ids for e in i["assetEvidence"]]
        self.assertEqual(len(evidences), 15)
        for evidence in evidences:
            digest = hashlib.sha256((ROOT / evidence["path"]).read_bytes()).hexdigest()
            self.assertEqual(digest, evidence["sha256"], evidence["path"])


if __name__ == "__main__":
    unittest.main()
