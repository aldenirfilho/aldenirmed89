"""RespiraCrit e RespiraSense em inglês: geradas da página PT, sem texto pendente e com a mesma lógica."""

from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts_admin"))

import build_english_respira as builder  # noqa: E402

VENT = builder.VENT


class RespiraEnglishTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.outputs, cls.translator = builder.build()

    def test_english_files_are_up_to_date_and_fully_translated(self) -> None:
        for path, text in self.outputs.items():
            self.assertEqual(path.read_text(encoding="utf-8"), text, path)
        self.assertEqual(builder.missing(self.translator), [])

    def test_translator_changes_only_text(self) -> None:
        identity = builder.Translator({})
        for source, _, kind in builder.TARGETS:
            text = (VENT / source).read_text(encoding="utf-8")
            self.assertEqual(identity.page(text) if kind == "html" else identity.script(text), text)

    def test_translations_keep_every_number_and_placeholder(self) -> None:
        for portuguese, english in self.translator.mapping.items():
            for pattern in (r"\d+", r"\{\d\}"):
                self.assertCountEqual(re.findall(pattern, portuguese), re.findall(pattern, english), portuguese)
            self.assertNotRegex(english, r"['\"]", portuguese)

    def test_language_switch_and_offline_copy(self) -> None:
        for portuguese, english, back in (
            ("respiracrit.html", "en/respiracrit.html", "../respiracrit.html"),
            ("respirasense/index.html", "respirasense/en/index.html", "../index.html"),
        ):
            target = "en/" + Path(portuguese).name
            self.assertIn(f'href="{target}" hreflang="en" lang="en"', (VENT / portuguese).read_text(encoding="utf-8"))
            page = (VENT / english).read_text(encoding="utf-8")
            self.assertIn('<html lang="en">', page)
            self.assertIn(f'href="{back}" hreflang="pt-BR" lang="pt-BR"', page)
            self.assertNotIn("<base", page)  # o build injeta caminhos relativos à pasta da página
            links = set(re.findall(r'\s(?:href|src)="([^"#$?]+)"', page)) | set(re.findall(r"'(\.\./vg70/[^']+)'", page))
            for link in links:
                if not link.startswith(("http", "data:")):
                    self.assertTrue(((VENT / english).parent / link).resolve().is_file(), f"{english}: {link}")
            self.assertLess(len(page[: page.lower().index("charset=")].encode()), 1024)
        worker = (VENT / "respirasense/sw.js").read_text(encoding="utf-8")
        for asset in ("index.html", "app.js", "pwa.js", "manifest.webmanifest"):
            self.assertIn(f'"./en/{asset}"', worker)
        manifest = json.loads((VENT / "respirasense/en/manifest.webmanifest").read_text(encoding="utf-8"))
        self.assertEqual(manifest["lang"], "en")


if __name__ == "__main__":
    unittest.main()
