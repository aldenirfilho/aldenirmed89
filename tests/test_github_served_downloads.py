"""ZIPs grandes do Atlas de Semiologia saem do artefato e baixam pelo GitHub."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts_admin"))

import build_public_site as bps  # noqa: E402


class GithubServedDownloadsTests(unittest.TestCase):
    def test_files_still_exist_in_repository(self):
        for relative in bps.GITHUB_SERVED_DOWNLOADS:
            self.assertTrue((ROOT / relative).is_file(), relative)

    def test_skipped_from_artifact(self):
        for relative in bps.GITHUB_SERVED_DOWNLOADS:
            self.assertTrue(bps.should_skip(ROOT, ROOT / relative))

    def test_links_are_rewritten_relative_to_each_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            atlas = site / "24_Semiologia/Atlas/index.html"
            neuro = site / "01_Modulos_Clinicos/X/index.html"
            other = site / "outra/index.html"
            for page in (atlas, neuro, other):
                page.parent.mkdir(parents=True)
            atlas.write_text('<a href="Semiologia_Neurologica_20_Imagens.zip">n</a>', encoding="utf-8")
            neuro.write_text('<a href="../../24_Semiologia/Atlas/Semiologia_Neurologica_20_Imagens.zip">n</a>', encoding="utf-8")
            other.write_text('<a href="Semiologia_Neurologica_20_Imagens.zip">n</a>', encoding="utf-8")
            self.assertEqual(bps.point_large_downloads_to_github(site), 2)
            expected = bps.GITHUB_RAW_BASE + "24_Semiologia/Atlas/Semiologia_Neurologica_20_Imagens.zip"
            self.assertIn(expected, atlas.read_text(encoding="utf-8"))
            self.assertIn(expected, neuro.read_text(encoding="utf-8"))
            self.assertNotIn("github.com", other.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
