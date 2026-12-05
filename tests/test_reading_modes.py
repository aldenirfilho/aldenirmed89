"""Modos de leitura globais: OpenDyslexic, Códice e Pergaminho."""

import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts_admin"))

import build_public_site  # noqa: E402

CSS = ROOT / "assets/reading-modes/reading-modes.css"
JS = ROOT / "assets/reading-modes/reading-modes.js"


def _luminance(hex_color: str) -> float:
    value = hex_color.lstrip("#")
    channels = [int(value[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def _contrast(a: str, b: str) -> float:
    la, lb = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def _tokens(css: str, mode: str) -> dict:
    block = re.search(r'html\[data-rm-style="%s"\]\s*\{([^}]*)\}' % mode, css)
    assert block, mode
    return dict(re.findall(r"--rm-([a-z-]+):\s*(#[0-9A-Fa-f]{6})", block.group(1)))


class ReadingModesAssetsTest(unittest.TestCase):
    def test_assets_exist_and_fonts_are_local(self):
        css = CSS.read_text(encoding="utf-8")
        self.assertTrue(JS.is_file())
        for font in ("OpenDyslexic-Regular.woff2", "OpenDyslexic-Bold.woff2", "OFL.txt"):
            self.assertTrue((ROOT / "assets/fonts/opendyslexic" / font).is_file(), font)
        self.assertIn('url("../fonts/opendyslexic/OpenDyslexic-Regular.woff2")', css)
        self.assertNotIn("http://", css)
        self.assertNotIn("https://", css)

    def test_modes_and_storage_key(self):
        js = JS.read_text(encoding="utf-8")
        self.assertIn('"antigravity:reading-modes:v1"', js)
        for label in ("OpenDyslexic", "Códice", "Pergaminho"):
            self.assertIn(label, js)
        self.assertNotIn("innerHTML", js)
        self.assertNotIn(".style.", js)
        self.assertNotIn("fetch(", js)

    def test_styles_meet_wcag_aaa_contrast(self):
        css = CSS.read_text(encoding="utf-8")
        for mode in ("codice", "pergaminho"):
            tokens = _tokens(css, mode)
            for role in ("ink", "heading", "link", "accent"):
                for surface in ("paper", "surface", "solid"):
                    ratio = _contrast(tokens[role], tokens[surface])
                    self.assertGreaterEqual(ratio, 7.0, f"{mode}: {role} sobre {surface} = {ratio:.2f}")

    def test_screen_only_and_media_preserved(self):
        css = CSS.read_text(encoding="utf-8")
        self.assertIn("@media print", css)
        self.assertIn("img, picture, video, canvas, iframe", css)

    def test_service_worker_precaches_reading_assets(self):
        worker = (ROOT / "sw.js").read_text(encoding="utf-8")
        for asset in (
            "./assets/reading-modes/reading-modes.css",
            "./assets/reading-modes/reading-modes.js",
            "./assets/fonts/opendyslexic/OpenDyslexic-Regular.woff2",
        ):
            self.assertIn(f'"{asset}"', worker)


class ReadingModesInjectionTest(unittest.TestCase):
    def _site(self, files: dict) -> Path:
        tmp = Path(tempfile.mkdtemp())
        for relative, html in files.items():
            path = tmp / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(html, encoding="utf-8")
        return tmp

    def test_injects_relative_script_in_head(self):
        site = self._site({
            "index.html": "<html><head><title>x</title></head><body><p>a</p></body></html>",
            "a/b/page.html": "<html><head></head><body></body></html>",
        })
        self.assertEqual(build_public_site.inject_reading_modes(site), 2)
        root_html = (site / "index.html").read_text(encoding="utf-8")
        deep_html = (site / "a/b/page.html").read_text(encoding="utf-8")
        self.assertIn('<script src="assets/reading-modes/reading-modes.js" data-reading-modes></script>\n</head>', root_html)
        self.assertIn('src="../../assets/reading-modes/reading-modes.js"', deep_html)
        # Idempotente.
        self.assertEqual(build_public_site.inject_reading_modes(site), 0)

    def test_respects_csp_previews_and_exclusions(self):
        strict = (
            '<html><head><meta http-equiv="Content-Security-Policy" '
            "content=\"default-src 'none'; style-src 'unsafe-inline'\"></head><body></body></html>"
        )
        allowed = (
            '<html><head><meta http-equiv="Content-Security-Policy" '
            "content=\"default-src 'self'; script-src 'self' https://gc.zgo.at\"></head><body>"
            "<script>const t='<meta http-equiv=\"Content-Security-Policy\" content=\"default-src none\">';</script>"
            "</body></html>"
        )
        excluded = next(iter(build_public_site.PUBLIC_DOCUMENT_TRANSFORM_EXCLUSIONS))
        site = self._site({
            "strict.html": strict,
            "allowed.html": allowed,
            build_public_site.LIBRARY_ROOT_PREFIX + "previews/p.html": "<html><head></head></html>",
            excluded: "<html><head></head><body></body></html>",
        })
        self.assertEqual(build_public_site.inject_reading_modes(site), 1)
        self.assertNotIn("reading-modes.js", (site / "strict.html").read_text(encoding="utf-8"))
        self.assertIn("reading-modes.js", (site / "allowed.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
