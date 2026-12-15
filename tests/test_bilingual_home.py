"""Home bilíngue: en/index.html é gerado da home PT e precisa estar em dia e 100% traduzido."""
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts_admin"))

from build_english_home import translate_home  # noqa: E402


class BilingualHomeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pt = (ROOT / "index.html").read_text(encoding="utf-8")
        cls.en = (ROOT / "en/index.html").read_text(encoding="utf-8")

    def test_generated_file_is_current_and_fully_translated(self):
        result = subprocess.run(
            [sys.executable, "scripts_admin/build_english_home.py", "--check"],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_english_page_identity(self):
        self.assertRegex(self.en, r'<html\b[^>]*lang="en"')
        self.assertIn('<base href="../">', self.en)
        self.assertIn('hreflang="pt-BR" href="https://aldenirfilho.github.io/aldenirmed89/"', self.en)
        self.assertIn('<link rel="canonical" href="https://aldenirfilho.github.io/aldenirmed89/en/">', self.en)
        self.assertIn("Skip to main content", self.en)
        self.assertIn("Free and open forever", self.en)

    def test_language_switch_points_back_to_portuguese(self):
        self.assertIn('href="index.html" hreflang="pt-BR" lang="pt-BR"', self.en)
        self.assertNotIn('href="en/index.html"', self.en)
        self.assertIn('href="en/index.html" hreflang="en" lang="en"', self.pt)

    def test_images_with_portuguese_text_have_english_version(self):
        self.assertIn("assets/i18n/en/aldenirmed-360x-launch-card-en.png", self.en)
        self.assertNotIn("aldenirmed-360x-launch-card.png", self.en)
        self.assertTrue((ROOT / "assets/i18n/en/aldenirmed-360x-launch-card-en.png").is_file())

    def test_structure_is_preserved(self):
        count = lambda html, pattern: len(re.findall(pattern, html))
        for pattern in (r"<section\b", r"<a\b", r"<script\b", r"<img\b", r'\sid="'):
            self.assertEqual(count(self.pt, pattern), count(self.en, pattern) - (1 if pattern == r"<script\b" else 0), pattern)

    def test_public_build_mode_rewrites_canonical(self):
        page = '<html lang="pt-BR"><head><link rel="canonical" href="https://aldenirfilho.github.io/aldenirmed89/"></head><body>Início</body></html>'
        html, _ = translate_home(page, "en", public_page=True)
        self.assertIn('href="https://aldenirfilho.github.io/aldenirmed89/en/"', html)

    def test_mapping_has_no_empty_translations(self):
        data = json.loads((ROOT / "data/i18n/home.en.json").read_text(encoding="utf-8"))
        for kind in ("text", "attr", "js"):
            for pt, en in data[kind].items():
                self.assertTrue(en.strip(), pt)



class BilingualBlogFeedTests(unittest.TestCase):
    def test_every_blog_post_has_english_metadata(self):
        pt = json.loads((ROOT / "blog-plantao/data/posts.json").read_text(encoding="utf-8"))
        en = json.loads((ROOT / "blog-plantao/data/posts.en.json").read_text(encoding="utf-8"))["posts"]
        for post in pt["posts"]:
            with self.subTest(slug=post["slug"]):
                self.assertIn(post["slug"], en, "post novo precisa de título/tema/resumo em posts.en.json")
                for key in ("title", "tema", "resumo"):
                    self.assertTrue(en[post["slug"]].get(key, "").strip())


class AuditHonorsBaseHrefTests(unittest.TestCase):
    def test_relative_base_resolves_assets_like_the_browser(self):
        import tempfile
        from audit_public_links import audit
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "assets").mkdir()
            (root / "assets/app.css").write_text("", encoding="utf-8")
            (root / "en").mkdir()
            (root / "en/index.html").write_text(
                '<html lang="en"><head><title>t</title><base href="../">'
                '<link rel="stylesheet" href="assets/app.css"></head><body></body></html>',
                encoding="utf-8",
            )
            self.assertEqual([], audit(root)["brokenLocalReferences"])
            (root / "en/index.html").write_text(
                '<html lang="en"><head><title>t</title>'
                '<link rel="stylesheet" href="assets/app.css"></head><body></body></html>',
                encoding="utf-8",
            )
            self.assertEqual(1, len(audit(root)["brokenLocalReferences"]))


if __name__ == "__main__":
    unittest.main()
