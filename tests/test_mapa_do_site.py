"""Mapa do site: seções navegáveis só com páginas presentes no artefato público."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("mapa_site_builder", ROOT / "scripts_admin/build_public_site.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class MapaDoSiteTests(unittest.TestCase):
    def test_sections_list_hubs_modules_posts_and_tools_without_404(self):
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            pages = {
                "index.html": "<title>Início</title>",
                "blog-plantao/index.html": "<title>Blog</title>",
                "blog-plantao/post-a/index.html": "<title>Post A</title>",
                "01_Modulos_Clinicos/Delirium_UTI/index.html": "<title>Delirium</title>",
                "calculadoras/sodio.html": "<title>Sódio &amp; disnatremia</title>",
                "apps/iot/index.html": "<title>App IOT</title>",
                "ecossistema/index.html": "<title>Ecossistema</title>",
            }
            for rel, text in pages.items():
                (site / rel).parent.mkdir(parents=True, exist_ok=True)
                (site / rel).write_text(text, encoding="utf-8")
            (site / "blog-plantao/data").mkdir()
            (site / "blog-plantao/data/posts.json").write_text(json.dumps({"posts": [
                {"title": "Post A", "url": "blog-plantao/post-a/index.html"},
                {"title": "Post fantasma", "url": "blog-plantao/nao-existe/index.html"},
            ]}), encoding="utf-8")
            manifest = {
                "modules": [
                    {"label": "Delirium UTI", "path": "01_Modulos_Clinicos/Delirium_UTI/index.html"},
                    {"label": "Módulo ausente", "path": "01_Modulos_Clinicos/Ausente/index.html"},
                ],
                "canonicalRoutes": {"eco": "ecossistema/index.html"},
            }
            builder.write_html_search_index(site, [builder.PUBLIC_BASE_URL], manifest)
            html = (site / "mapa-do-site.html").read_text(encoding="utf-8")
            base = builder.PUBLIC_BASE_URL
            for rel in ("blog-plantao/index.html", "blog-plantao/post-a/index.html",
                        "01_Modulos_Clinicos/Delirium_UTI/index.html", "calculadoras/sodio.html",
                        "apps/iot/index.html", "ecossistema/index.html"):
                self.assertIn(f'href="{base}{rel}"', html)
            self.assertNotIn("nao-existe", html)
            self.assertNotIn("Ausente", html)
            self.assertIn("Sódio &amp; disnatremia", html)
            for section in ('id="hubs"', 'id="modulos"', 'id="blog"', 'id="calculadoras"', 'id="ecossistema"', 'id="todas"'):
                self.assertIn(section, html)
            self.assertNotIn("<script", html)
            self.assertIn('lang="pt-BR"', html)

    def test_retired_turbo_temi_product_is_not_linked_from_ecosystem(self):
        catalog = (ROOT / "ecossistema/data/catalog.json").read_text(encoding="utf-8")
        painel = (ROOT / "ecossistema/painel.html").read_text(encoding="utf-8")
        self.assertNotIn("23_Cosmos_NEXUS/products/maquina-turbo-temi-360x", catalog)
        self.assertNotIn("23_Cosmos_NEXUS/products/maquina-turbo-temi-360x", painel)

    def test_meta_csp_has_no_ignored_frame_ancestors(self):
        for rel in ("18_Centro_Tripulacao/index.html", "20_Conheca_Aldenir/index.html",
                    "01_Modulos_Clinicos/Delirium_UTI/index.html", "01_Modulos_Clinicos/Sepse_Choque_Septico/index.html",
                    "01_Modulos_Clinicos/Hepatite_Alcool_Associada/index.html",
                    "01_Modulos_Clinicos/Semiologia_Neurologica_Topografica/index.html"):
            with self.subTest(page=rel):
                self.assertNotIn("frame-ancestors", (ROOT / rel).read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
