"""Canal no YouTube: página, downloads, seção na home, rota e registro."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "canal/data/aulas.json").read_text(encoding="utf-8"))
PAGE = (ROOT / "canal/index.html").read_text(encoding="utf-8")
HOME = (ROOT / "index.html").read_text(encoding="utf-8")


class CanalYoutubeTest(unittest.TestCase):
    def test_generated_page_and_registry_are_current(self):
        result = subprocess.run(
            [sys.executable, "scripts_admin/build_canal_youtube.py", "--check"],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_every_lesson_offers_video_apostila_and_slides(self):
        for lesson in DATA["aulas"]:
            slug = lesson["slug"]
            self.assertIn(f"https://www.youtube.com/watch?v={lesson['videoId']}", PAGE)
            for kind in ("apostila", "slides"):
                relative = f"downloads/{slug}-{kind}.pdf"
                self.assertIn(f'href="{relative}"', PAGE)
                self.assertEqual((ROOT / "canal" / relative).read_bytes()[:5], b"%PDF-", relative)

    def test_downloads_stay_small_enough_for_pages(self):
        for path in (ROOT / "canal/downloads").glob("*.pdf"):
            self.assertLess(path.stat().st_size, 5_000_000, path.name)

    def test_home_links_the_section_the_page_and_the_channel(self):
        self.assertEqual(HOME.count('<section id="canal-youtube"'), 1)
        self.assertIn('href="#canal-youtube"', HOME)
        self.assertGreaterEqual(HOME.count('href="canal/index.html"'), 2)
        self.assertIn('href="https://www.youtube.com/@aldenirmed89"', HOME)

    def test_canonical_route(self):
        manifest = json.loads((ROOT / "data/site_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["canonicalRoutes"]["canal_youtube"], "canal/index.html")


if __name__ == "__main__":
    unittest.main()
