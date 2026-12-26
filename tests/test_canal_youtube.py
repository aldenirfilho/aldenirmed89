"""Canal no YouTube: página, downloads, seção na home, rota e registro."""

import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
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
                if "drive" in lesson:
                    self.assertIn(f"https://drive.google.com/file/d/{lesson['drive'][kind]['id']}/view", PAGE)
                    continue
                relative = f"downloads/{slug}-{kind}.pdf"
                self.assertIn(f'href="{relative}"', PAGE)
                self.assertEqual((ROOT / "canal" / relative).read_bytes()[:5], b"%PDF-", relative)

    def test_drive_lesson_needs_no_local_pdf_and_rejects_bad_ids(self):
        spec = importlib.util.spec_from_file_location("build_canal", ROOT / "scripts_admin/build_canal_youtube.py")
        build = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(build)
        data = copy.deepcopy(DATA)
        lesson = data["aulas"][0]
        lesson["drive"] = {kind: {"id": f"{kind}-" + "a" * 25, "bytes": 1_500_000} for kind in ("apostila", "slides")}
        with tempfile.TemporaryDirectory() as folder:
            build.DATA = Path(folder) / "aulas.json"
            build.DATA.write_text(json.dumps(data), encoding="utf-8")
            page = build.render(build.load())
            self.assertIn(f"https://drive.google.com/file/d/{lesson['drive']['slides']['id']}/view", page)
            self.assertNotIn(f"downloads/{lesson['slug']}-slides.pdf", page)
            self.assertNotIn(f"canal/downloads/{lesson['slug']}-slides.pdf", build.public_paths(data))
            lesson["drive"]["slides"]["id"] = '"><script>'
            build.DATA.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaises(ValueError):
                build.load()

    def test_page_links_the_public_drive_folder(self):
        self.assertIn(f'href="{DATA["canal"]["pastaDrive"]}"', PAGE)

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
