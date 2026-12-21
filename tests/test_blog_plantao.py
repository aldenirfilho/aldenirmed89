"""Blog de Plantão UTI: fonte Markdown, páginas geradas, índice, home e publicação."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts_admin/build_blog_plantao.py"


def load_builder():
    spec = importlib.util.spec_from_file_location("build_blog_plantao", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


BLOG = load_builder()
HOME = (ROOT / "index.html").read_text(encoding="utf-8")
FEED = json.loads((ROOT / "blog-plantao/data/posts.json").read_text(encoding="utf-8"))
INDEX = (ROOT / "blog-plantao/index.html").read_text(encoding="utf-8")


class BlogPlantaoTest(unittest.TestCase):
    def test_generated_output_is_current(self) -> None:
        result = subprocess.run([sys.executable, str(SCRIPT), "--check"], cwd=ROOT,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_every_post_has_required_frontmatter_and_page(self) -> None:
        posts = BLOG.load_posts()
        self.assertGreaterEqual(len(posts), 1)
        for post in posts:
            for key in BLOG.REQUIRED:
                self.assertTrue(post["meta"].get(key), f"{post['source']}: {key}")
            page = ROOT / "blog-plantao" / post["meta"]["slug"] / "index.html"
            self.assertTrue(page.is_file(), page)
            html = page.read_text(encoding="utf-8")
            self.assertIn('<html lang="pt-BR">', html)
            self.assertIn("Fontes a verificar", html)
            self.assertIn("dependem do protocolo local", html)

    def test_blog_subscription_continues_from_every_post(self):
        target = 'href="https://associados-aldenirmed-360x.aldenirmed.chatgpt.site/?canal=blog#boletim" rel="noreferrer"'
        self.assertIn(target, HOME)
        self.assertIn(target, INDEX)
        for row in FEED["posts"]:
            self.assertEqual((ROOT / row["url"]).read_text(encoding="utf-8").count(target), 1)

    def test_index_is_newest_first_with_tag_filter(self) -> None:
        dates = [p["date"] for p in FEED["posts"]]
        self.assertEqual(dates, sorted(dates, reverse=True))
        self.assertIn('id="blogBusca"', INDEX)
        self.assertIn('button type="button" class="tag" data-tag="milrinona"', INDEX)
        for post in FEED["posts"]:
            self.assertIn(f'href="{post["slug"]}/index.html"', INDEX)

    def test_home_links_and_latest_block(self) -> None:
        self.assertIn('href="blog-plantao/index.html" class="nav-highlight"', HOME)
        block = HOME[HOME.index(BLOG.HOME_START):HOME.index(BLOG.HOME_END)]
        self.assertIn(f'href="blog-plantao/{FEED["posts"][0]["slug"]}/index.html"', block)
        self.assertIn('class="bp360-updated"', block)
        self.assertIn('data-blog-feed="blog-plantao/data/posts.json"', HOME)
        order = [HOME.index('id="hero-heading"'), HOME.index('id="blog-plantao"'), HOME.index('id="comece"')]
        self.assertEqual(order, sorted(order))

    def test_markdown_converter_escapes_html_and_builds_tables(self) -> None:
        html, toc = BLOG.markdown("## Título\n\n<script>x</script> **forte**\n\n| a | b |\n|---|---|\n| 1 | 2 |\n", "../../")
        self.assertNotIn("<script>", html)
        self.assertIn("<strong>forte</strong>", html)
        self.assertIn("<table>", html)
        self.assertEqual(toc, [("titulo", "Título")])

    def test_first_post_cites_verified_references(self) -> None:
        page = (ROOT / "blog-plantao/milrinona-vasoespasmo-hsa/index.html").read_text(encoding="utf-8")
        for doi in ("10.1007/s12028-012-9701-5", "10.1007/s12028-021-01331-z",
                    "10.1161/STROKEAHA.107.492447", "10.1136/bmj.298.6674.636",
                    "10.1007/s12028-023-01713-5"):
            self.assertIn(doi, page)

    def test_folder_is_published_and_registered(self) -> None:
        spec = importlib.util.spec_from_file_location("builder_blog", ROOT / "scripts_admin/build_public_site.py")
        builder = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(builder)
        self.assertIn("blog-plantao", builder.OPTIONAL)
        manifest = json.loads((ROOT / "data/site_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["canonicalRoutes"]["blog_plantao"], "blog-plantao/index.html")
        registry = json.loads((ROOT / "data/editorial/registry.json").read_text(encoding="utf-8"))
        item = next(i for i in registry["items"] if i["id"] == BLOG.REGISTRY_ITEM_ID)
        self.assertEqual(item["classification"], "public-cited")
        self.assertIn("blog-plantao/index.html", item["paths"])


if __name__ == "__main__":
    unittest.main()


class BlogPlantaoImagesTest(unittest.TestCase):
    def test_brain_death_post_embeds_local_svg_figures(self) -> None:
        page = (ROOT / "blog-plantao/morte-encefalica-protocolo-cfm/index.html").read_text(encoding="utf-8")
        for name in ("fig-1-exame-clinico", "fig-2-teste-apneia", "fig-3-exames-complementares"):
            svg = ROOT / f"blog-plantao/morte-encefalica-protocolo-cfm/img/{name}.svg"
            self.assertTrue(svg.is_file(), svg)
            self.assertIn(f'src="../../blog-plantao/morte-encefalica-protocolo-cfm/img/{name}.svg"', page)
        self.assertEqual(page.count("<figure>"), 3)
        self.assertIn("2.173/2017", page)

    def test_image_with_missing_file_is_rejected(self) -> None:
        with self.assertRaises(Exception):
            BLOG.markdown("![x](blog-plantao/nao-existe.svg)", "../../")
