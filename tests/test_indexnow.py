"""Testes offline do escopo/fail-closed da notificação IndexNow."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from xml.sax.saxutils import escape

from scripts_admin import indexnow


class IndexNowTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.site = Path(self.tmp.name)
        for filename in ("index.html", "en/index.html", "module.html", "unchanged.html"):
            path = self.site / filename
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("fixture", encoding="utf-8")
        self.urls = [indexnow.BASE_URL + p for p in ("", "en/", "module.html", "unchanged.html")]
        self.write_sitemap(self.urls)

    def tearDown(self):
        self.tmp.cleanup()

    def write_sitemap(self, urls):
        data = '<?xml version="1.0"?><urlset xmlns="' + indexnow.SITEMAP_NS + '">'
        data += "".join("<url><loc>" + escape(url) + "</loc></url>" for url in urls)
        (self.site / "sitemap.xml").write_text(data + "</urlset>", encoding="utf-8")

    def test_prepare_and_initial_payload(self):
        key_file = indexnow.prepare(self.site)
        self.assertEqual(key_file.name, indexnow.KEY + ".txt")
        self.assertEqual(key_file.read_text(), indexnow.KEY)
        self.assertEqual(indexnow.prepare(self.site), key_file)
        payload = indexnow.make_payload(self.site, initial=True)
        self.assertEqual(payload["host"], "aldenirfilho.github.io")
        self.assertEqual(payload["key"], indexnow.KEY)
        self.assertEqual(payload["keyLocation"], indexnow.BASE_URL + key_file.name)
        self.assertEqual(payload["urlList"], sorted(self.urls))
        self.assertNotIn(payload["keyLocation"], payload["urlList"])
        json.dumps(payload)

    def test_changed_only_and_no_repeat(self):
        indexnow.prepare(self.site)
        payload = indexnow.make_payload(
            self.site, initial=False, changed_paths={"en/index.html", "module.html", "private/foo.html"}
        )
        expected = sorted([indexnow.BASE_URL + "en/", indexnow.BASE_URL + "module.html"])
        self.assertEqual(payload["urlList"], expected)
        self.assertIsNone(indexnow.make_payload(self.site, initial=False, changed_paths={"assets/foo.css"}))
        self.assertIsNone(indexnow.make_payload(self.site, initial=False))

    def test_foreign_or_ambiguous_url_rejected(self):
        for url in [
            "http://aldenirfilho.github.io/aldenirmed89/",
            "https://evil.example/aldenirmed89/",
            "https://attacker@aldenirfilho.github.io/aldenirmed89/",
            "https://aldenirfilho.github.io/aldenirmed89-other/",
            "https://aldenirfilho.github.io/realmetaverso/",
            indexnow.BASE_URL + "?view=all",
            indexnow.BASE_URL + "#fragment",
            indexnow.BASE_URL + "../private.html",
            indexnow.BASE_URL + "%2e%2e/private.html",
            indexnow.BASE_URL + "%252e%252e/private.html",
            indexnow.BASE_URL + "%2fprivate.html",
            indexnow.BASE_URL + "%5cprivate.html",
            indexnow.BASE_URL + "%00private.html",
            indexnow.BASE_URL + "private/record.html",
            indexnow.BASE_URL + "_private/record.html",
            indexnow.BASE_URL + "inbox/record.html",
            indexnow.BASE_URL + "report.pdf",
        ]:
            with self.subTest(url=url):
                self.write_sitemap(self.urls + [url])
                with self.assertRaises((ValueError, UnicodeError)):
                    indexnow.prepare(self.site)
                self.assertFalse((self.site / indexnow.KEY_FILENAME).exists())

    def test_duplicate_missing_and_non_urlset_rejected(self):
        invalid_lists = [
            self.urls + [self.urls[0]],
            self.urls + [indexnow.BASE_URL + "missing.html"],
            self.urls[1:],
        ]
        for urls in invalid_lists:
            self.write_sitemap(urls)
            with self.assertRaises(ValueError):
                indexnow.prepare(self.site)
        (self.site / "sitemap.xml").write_text("<sitemapindex/>")
        with self.assertRaises(ValueError):
            indexnow.prepare(self.site)

    def test_existing_key_is_not_overwritten(self):
        key_file = self.site / indexnow.KEY_FILENAME
        key_file.write_text("changed")
        with self.assertRaises(ValueError):
            indexnow.prepare(self.site)
        self.assertEqual(key_file.read_text(), "changed")
        with self.assertRaises(ValueError):
            indexnow.make_payload(self.site, initial=True)

    def test_symlink_escape_from_artifact_rejected(self):
        with tempfile.TemporaryDirectory() as outside:
            target = Path(outside) / "page.html"
            target.write_text("not public")
            (self.site / "linked.html").symlink_to(target)
            self.write_sitemap(self.urls + [indexnow.BASE_URL + "linked.html"])
            with self.assertRaises(ValueError):
                indexnow.prepare(self.site)

    def test_git_plan_no_initial_when_script_exists(self):
        before, after = "a" * 40, "b" * 40
        with patch.object(indexnow.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)):
            with patch.object(indexnow.subprocess, "check_output", return_value=b"index.html\0"):
                self.assertEqual(indexnow.git_plan(before, after), (False, {"index.html"}))

    def test_git_plan_initial_when_script_added(self):
        before, after = "a" * 40, "b" * 40
        results = [subprocess.CompletedProcess([], n) for n in (0, 0, 1)]
        with patch.object(indexnow.subprocess, "run", side_effect=results):
            with patch.object(indexnow.subprocess, "check_output", return_value=b"scripts_admin/indexnow.py\0"):
                self.assertEqual(indexnow.git_plan(before, after), (True, {indexnow.SCRIPT_PATH}))

    def test_git_plan_rejects_unknown_or_empty_before(self):
        with self.assertRaises(ValueError):
            indexnow.git_plan("0" * 40, "a" * 40)
        with self.assertRaises(ValueError):
            indexnow.git_plan("main", "a" * 40)


if __name__ == "__main__":
    unittest.main()
