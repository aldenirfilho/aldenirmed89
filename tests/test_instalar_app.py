"""Página de instalação do app (PWA) e QR code estático."""

from __future__ import annotations

import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = (ROOT / "instalar/index.html").read_text(encoding="utf-8")
HOME = (ROOT / "index.html").read_text(encoding="utf-8")
MANIFEST = json.loads((ROOT / "manifest.webmanifest").read_text(encoding="utf-8"))


def load_qr_builder():
    spec = importlib.util.spec_from_file_location(
        "build_install_qr", ROOT / "scripts_admin/build_install_qr.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class InstallPageTest(unittest.TestCase):
    def test_page_links_manifest_and_service_worker(self):
        self.assertIn('rel="manifest" href="../manifest.webmanifest"', PAGE)
        self.assertIn("register('../sw.js',{scope:'../'", PAGE)
        self.assertIn("beforeinstallprompt", PAGE)
        self.assertIn("Adicionar à Tela de Início", PAGE)

    def test_manifest_is_installable(self):
        sizes = {icon["sizes"] for icon in MANIFEST["icons"]}
        self.assertTrue({"192x192", "512x512"} <= sizes)
        self.assertEqual(MANIFEST["display"], "standalone")
        self.assertEqual(MANIFEST["start_url"], "./")
        for icon in MANIFEST["icons"]:
            self.assertTrue((ROOT / icon["src"]).is_file(), icon["src"])

    def test_page_uses_versioned_qr_assets(self):
        for name in ("aldenirmed-360x-instalar-qr.svg", "aldenirmed-360x-instalar-qr.png"):
            self.assertTrue((ROOT / "assets/install-qr" / name).is_file())
            self.assertIn(f"../assets/install-qr/{name}", PAGE)
        self.assertNotIn("api.qrserver", PAGE)
        self.assertNotIn("chart.googleapis", PAGE)

    def test_home_points_to_install_page(self):
        self.assertIn('id="instalar-qr"', HOME)
        self.assertIn('href="instalar/index.html"', HOME)
        self.assertIn('src="assets/install-qr/aldenirmed-360x-instalar-qr.svg"', HOME)

    def test_public_build_and_registry_include_page(self):
        spec = importlib.util.spec_from_file_location(
            "build_public_site", ROOT / "scripts_admin/build_public_site.py"
        )
        builder = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(builder)
        self.assertIn("instalar", builder.OPTIONAL)
        registry = json.loads((ROOT / "data/editorial/registry.json").read_text(encoding="utf-8"))
        item = next(i for i in registry["items"] if i["id"] == "release-instalar-app-qr-2026-12-09")
        self.assertIn("instalar/index.html", item["paths"])


class InstallQrTest(unittest.TestCase):
    def test_qr_encodes_install_url_and_svg_is_current(self):
        qr_builder = load_qr_builder()
        qr_builder.self_test()
        qr = qr_builder.build_matrix(qr_builder.INSTALL_URL)
        qr_builder.verify_matrix(qr, qr_builder.INSTALL_URL)
        self.assertTrue(qr_builder.INSTALL_URL.startswith("https://aldenirfilho.github.io/aldenirmed89/instalar/"))
        current = qr_builder.SVG_PATH.read_text(encoding="utf-8")
        self.assertEqual(current, qr_builder.render_svg(qr))


if __name__ == "__main__":
    unittest.main()
