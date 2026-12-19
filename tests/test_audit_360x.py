"""Contratos de auditoria 360X com falhas simuladas e sem rede."""
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts_admin.audit_360x import (
    Audit, BLOG, CORE, COUNTER, DAILY, MESSAGES, ROOT, markdown, probe
)


class AuditTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def put(self, name, data):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(data, bytes):
            path.write_bytes(data)
        else:
            path.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")

    def test_covers_detect_bad_metadata_and_repeated_file(self):
        posts = [{"url": f"blog-plantao/{slug}/index.html"} for slug in ("a", "b", "c")]
        cover = next((ROOT / "blog-plantao").glob("*/img/capa.webp")).read_bytes()
        miniatures = sorted((ROOT / "blog-plantao").glob("*/img/mini.webp"))
        for i, post in enumerate(posts):
            post["thumbnail"] = f"blog-plantao/{i}/mini.webp"
            self.put(post["thumbnail"], miniatures[i].read_bytes())
        self.put(BLOG, {"posts": posts})
        for post in posts[:2]:
            self.put(post["url"], '<img width="100" height="60" class="post-cover" src="a.webp" alt="Exemplo">')
            self.put(Path(post["url"]).parent / "a.webp", cover)
        self.put(posts[2]["url"], '<img class="post-cover" alt="" src="truncada.webp">')
        self.put("blog-plantao/c/truncada.webp", cover[:-4])
        self.put(MESSAGES, '<script type="application/json" id="dados-posts">{"um": {}, "_fim": 0}</script>'
                           '<script type="application/json" id="capas-estudos">{"dois":{}}</script>')
        self.put("17_Portal_Vivo/index.html", '<script type="application/json" id="capas-portal">{"a":"arte"}</script>')
        self.put("17_Portal_Vivo/data/posts.json", {"posts": [{"id":"a"}]})
        self.put("17_Portal_Vivo/capas/arte.svg", (ROOT / "17_Portal_Vivo/capas/ecg.svg").read_bytes())
        with patch.object(Audit, "check"):
            report = Audit(self.root).run(["capas"], "P2")
        self.assertEqual(report["summary"]["ilustrações distintas do Portal Vivo"], 1)
        self.assertEqual(report["summary"]["capas distintas de plantão"], 1)
        self.assertEqual(report["totals"]["P1"], 3)  # alt, truncamento e estudo sem capa
        self.assertEqual(report["summary"]["miniaturas distintas de plantão"], 3)
        self.assertEqual([f["target"] for f in report["findings"]], [posts[1]["url"]])

    def test_bad_metric_report_does_not_expose_raw_fields_or_mask_other_agents(self):
        self.put(DAILY, {"status": "unavailable", "days": [{"raw": "DADO_INDEVIDO"}]})
        self.put("data/site-analytics.json", {"siteCode": "aldenirrochadeoliveirafilho1989",
                                            "enabled": True, "routes": [{"path": "index.html", "label": "Home"}]})
        self.put("index.html", "<html><img><img id=x><div id=x></div></html>")
        self.put("data/site_manifest.json", {"canonicalRoutes": {"home": "index.html"}})
        self.put(BLOG, {"posts": []})
        (self.root / CORE).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / CORE, self.root / CORE)
        with patch("scripts_admin.audit_360x.probe") as online:
            report = Audit(self.root).run(["visitas", "acessibilidade"])
            online.assert_not_called()
        failed = {item["target"] for item in report["findings"]}
        self.assertIn(DAILY, failed)
        self.assertIn("index.html", failed)
        self.assertNotIn("DADO_INDEVIDO", json.dumps(report))

    def test_no_network_for_arbitrary_hosts_and_private_urls(self):
        with patch("scripts_admin.audit_360x.build_opener") as transport:
            for url in ["https://aldenirfilho.github.io.attacker.invalid/",
                        "https://example.invalid@aldenirfilho.github.io/", "http://localhost/",
                        "https://aldenirfilho.github.io/a/?contact=example", COUNTER + "?private=true"]:
                self.assertNotEqual(probe(url), "ok")
            transport.assert_not_called()

    def test_editorial_evidence_flags_wrong_digest_and_leaves_source_untouched(self):
        self.put("data/site_manifest.json", {})
        self.put("data/route_aliases.json", {})
        self.put("admin/desafios.html", "ok")
        self.put("data/desafios.json", {})
        self.put(MESSAGES, "texto revisado")
        evidence = {"path": MESSAGES, "sha256": "0" * 64}
        self.put("data/editorial/registry.json", {"items": [{"assetEvidence": [evidence]}]})
        with patch.object(Audit, "check"):
            report = Audit(self.root).run(["rotas"])
        self.assertEqual([f["target"] for f in report["findings"]], [MESSAGES])
        self.assertEqual((self.root / MESSAGES).read_text(encoding="utf-8"), "texto revisado")

    def test_counter_format_changes_are_warnings_without_counts(self):
        with patch("scripts_admin.audit_360x.build_opener") as transport:
            response = transport.return_value.open.return_value.__enter__.return_value
            response.headers = {"Access-Control-Allow-Origin": "*"}
            response.read.return_value = json.dumps({"count": "12\u202f456"}).encode()
            self.assertEqual(probe(COUNTER), "ok")
            response.read.return_value = b'{"count_unique":"12456"}'
            report = Audit(online=True).run(["visitas"])
            self.assertTrue(any(f["priority"] == "P2" for f in report["findings"]))
            self.assertNotIn("12456", markdown(report))

    def test_report_escapes_untrusted_targets(self):
        audit = Audit()
        audit.flag("x\n|<img> |", "Ação")
        rendered = markdown(audit.run([]))
        self.assertNotIn("<img>", rendered)
        self.assertNotIn("x\n|", rendered)
