"""Boletim, Atom e deduplicação. Não abre rede nem publica Releases."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from xml.etree import ElementTree as ET

from scripts_admin import community_updates as updates


SHA = "a" * 40
START = "b" * 40
DATE = "2026-12-21T00:00:00Z"
CHANNEL = (START, "2026-12-20T00:00:00Z", [])
RADAR = "15_Radar_Cientifico/data/radar.js"
POST = "25_Blog_Plantao/posts/2026-12-20-1234-novo-artigo.md"


class CommunityFeedTest(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.site = Path(work.name)
        self.write("blog-plantao/data/posts.json", json.dumps({"posts": [
            {"slug": "novo-artigo", "source": POST, "title": "texto clínico livre", "url": "https://example.com"},
            {"slug": "../inbox", "source": "inbox/rascunho.md"},
        ]}))
        self.write("blog-plantao/novo-artigo/index.html", "<html></html>")
        self.write("15_Radar_Cientifico/index.html", "<html></html>")
        self.write("13_RenalDose_Antimicrobianos/index.html", "<html></html>")
        self.write("18_Centro_Tripulacao/index.html", "<html></html>")
        self.history = [(SHA, DATE, [("A", POST), ("A", RADAR), ("A", "inbox/rascunho.md"),
                                     ("A", "01_Modulos_Clinicos/Infectologia_Critica/index.html"),
                                     ("A", "03_Calculadoras_E_Apps/assets/new.css")]), CHANNEL]

    def write(self, path, content):
        destination = self.site / path
        destination.parent.mkdir(exist_ok=True, parents=True)
        destination.write_text(content, encoding="utf-8")

    def fake_git(self, root, *args):
        if args[0] == "rev-parse":
            return SHA
        if args[0] == "tag":
            return ""
        if args[0] == "log":
            if "--diff-filter=A" in args:
                return START
            return "1797779397" if START in args else SHA + " 1797779397"
        if args[0] == "-c":
            return "@@" + SHA + " 1797779397\n\nA\t" + RADAR + "\n"
        raise AssertionError(args)

    def test_read_first_parent_and_missing_git(self):
        with patch.object(updates, "git", side_effect=self.fake_git):
            rev, _, log = updates.revisions(self.site)
        self.assertEqual((rev, log[-1][0], log[0][2]), (SHA, START, [["A", RADAR]]))
        with patch.object(updates, "git", side_effect=OSError):
            data = updates.build_updates(self.site, self.site)
        self.assertEqual("local", data["revision"])
        self.assertEqual(["comunidade"], [row["section"] for row in data["items"]])

    def test_no_old_news_no_raw_text_and_only_live_destinations(self):
        with patch.object(updates, "revisions", return_value=(SHA, DATE, self.history)):
            public = updates.build_updates(self.site, self.site)
            pending = updates.feed(self.site, self.site, START)["items"]
            self.assertEqual([], updates.feed(self.site, self.site, SHA)["items"])
            with self.assertRaises(ValueError):
                updates.feed(self.site, self.site, "desconhecido")
        folder = self.site / updates.FEEDS
        self.assertEqual(8, len(list(folder.glob("*.xml"))))
        self.assertEqual(pending, public["items"][:-1])
        self.assertEqual(["blog", "radar", "comunidade"], [row["section"] for row in public["items"]])
        self.assertEqual(public, json.loads((folder / "atualizacoes.json").read_text()))
        for xml in folder.glob("*.xml"):
            tree = ET.parse(xml)
            entries = tree.findall("{http://www.w3.org/2005/Atom}entry")
            expected = [r for r in public["items"] if xml.stem in ("todos", r["section"])]
            has_opening = xml.stem in ("radar",)
            self.assertEqual(len(expected) + int(has_opening), len(entries))
            self.assertNotIn("texto clínico livre", xml.read_text())
            self.assertNotIn("example.com", xml.read_text())
        self.assertEqual(3, len({item["id"] for item in public["items"]}))

    def test_new_essay_uses_verified_label_and_stable_identity(self):
        slug = "ia-e-a-primeira-vaga"
        source = "25_Blog_Plantao/posts/2026-12-21-0738-" + slug + ".md"
        path = "blog-plantao/" + slug + "/index.html"
        self.write(path, "<html></html>")
        self.write("blog-plantao/data/posts.json", json.dumps({"posts": [
            {"slug":slug, "source":source, "title":"texto livre", "tema":"tema livre"}
        ]}))
        with patch.object(updates, "revisions", return_value=(SHA, DATE, [(SHA, DATE, [("A", source)]), CHANNEL])):
            article = updates.feed(self.site, self.site)["items"][0]
        self.assertEqual(article["title"], "Novo artigo · IA, primeira vaga e formação médica")
        self.assertEqual(article["id"], updates.notice(SHA, DATE, "blog", "Blog de Plantão", path)["id"])

    def test_all_section_feeds_open_with_stable_links_and_no_bulk_email(self):
        for path in updates.LANDING.values():
            self.write(path.split("#")[0], "<html></html>")
        with patch.object(updates, "revisions", return_value=(SHA, DATE, [CHANNEL])):
            data = updates.build_updates(self.site, self.site)
            self.assertEqual([], updates.feed(self.site, self.site, START)["items"])
            self.assertEqual(1, len(data["items"]))
        for xml in (self.site / updates.FEEDS).glob("*.xml"):
            entries = ET.parse(xml).findall("{http://www.w3.org/2005/Atom}entry")
            self.assertEqual(1, len(entries))
            self.assertIn("AldenirMed 360X", xml.read_text())

    def test_changes_to_appearance_and_timestamp_do_not_notify(self):
        for name, before, after in [
            ("x.html", "<style>a</style><p>Olá</p>", "<style>b</style><p class='x'>Olá</p>"),
            ("x.json", '{"updatedAt":"ontem"}', '{"updatedAt":"hoje"}'),
            ("x.js", '// notice\n const x=3;\n"checkedAt": "ontem",', 'const x=3;\n"checkedAt": "hoje",'),
        ]:
            with patch.object(updates, "git", side_effect=[before, after]):
                self.assertFalse(updates.changed(self.site, SHA, name))
        with patch.object(updates, "git", side_effect=["<p>Olá</p>", "<p>Novidade</p>"]):
            self.assertTrue(updates.changed(self.site, SHA, "x.html"))

    def test_only_matching_live_pages_after_successful_deploy(self):
        with patch.object(updates, "git", side_effect=self.fake_git), \
             patch.object(updates, "revisions", return_value=(SHA, DATE, self.history)), \
             patch.object(updates, "api") as api, patch.object(updates, "fetch_public") as public, \
             patch.dict(os.environ, {"GITHUB_REPOSITORY": updates.REPO, "GITHUB_SHA": SHA,
                                     "GITHUB_EVENT_NAME": "schedule", "GITHUB_REF": "refs/heads/main"}):
            api.return_value = {"workflow_runs": []}
            with self.assertRaises(ValueError):
                updates.run(self.site, True)
            public.assert_not_called()
            api.return_value = {"workflow_runs": [{"head_sha": SHA, "head_branch": "main",
                                                   "event": "push", "conclusion": "success"}]}
            public.return_value = b'{"revision":"stale"}'
            with self.assertRaises(ValueError):
                updates.run(self.site, True)
            data = updates.feed(self.site, self.site)
            public.side_effect = lambda url: json.dumps(data).encode() if ".json?" in url else b"<html>"
            with patch("builtins.print"):
                updates.run(self.site)
            self.assertTrue(all(len(call.args) == 1 for call in api.call_args_list))
            runs = api.return_value
            api.side_effect = lambda path, payload=None: payload if path == "releases" else runs
            with patch("builtins.print"):
                updates.run(self.site, True)
            endpoint, release = api.call_args.args
            self.assertEqual("releases", endpoint)
            self.assertTrue(release["tag_name"].startswith(updates.TAG))
            self.assertEqual(SHA, release["target_commitish"])
            self.assertIn("blog-plantao/novo-artigo/index.html", release["body"])
            self.assertNotIn("texto clínico livre", release["body"])
            self.assertNotIn("Associação gratuita e avisos", release["body"])
            self.assertEqual("false", release["make_latest"])

    def test_manual_execution_cannot_send_and_no_double_publication(self):
        with patch.object(updates, "git", side_effect=[SHA, SHA, updates.TAG + "9999-12-31"]), \
             patch.object(updates, "api") as api, patch.dict(os.environ, {"GITHUB_EVENT_NAME": "workflow_dispatch"}):
            with self.assertRaises(ValueError):
                updates.run(self.site, True)
            with patch("builtins.print"):
                updates.run(self.site)
            api.assert_not_called()


if __name__ == "__main__":
    unittest.main()
