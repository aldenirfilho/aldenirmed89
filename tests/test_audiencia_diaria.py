import io
import json
import unittest
from datetime import date, timedelta
from unittest.mock import Mock, patch
from urllib.error import HTTPError

from scripts_admin import audiencia_diaria as monitor


DAY = date(2026, 12, 21)
END = DAY + timedelta(days=1)
HOME = ("index.html", "Página inicial")
BLOG = (monitor.BLOG, "Blog de Plantão")


def source(values):
    def read(path, start, end):
        return values.get((path, start))
    return read


class DailyAudienceTests(unittest.TestCase):
    def test_count_validation(self):
        for value in ("1 234", "1.234", "1,234", "1 234", 1234):
            self.assertEqual(monitor.number(value), 1234)
        for value in ("01.2", "1,212.567", -1, True, None, 2**53, [], "no data"):
            with self.assertRaises(ValueError):
                monitor.number(value)

    def test_catalog_uses_whitelisted_group(self):
        routes = monitor.catalog()
        self.assertEqual(routes["index.html"], HOME)
        self.assertTrue(any(path.startswith("blog-plantao/") and path != monitor.BLOG for path in routes))
        self.assertTrue(all(routes[path] == BLOG for path in routes if path.startswith("blog-plantao/")))

    def test_daily_groups_use_existing_public_pages_without_repeating_sections(self):
        from scripts_admin.build_public_site import ANALYTICS_EXCLUDED_PREFIXES, PUBLIC_DOCUMENT_TRANSFORM_EXCLUSIONS
        routes = monitor.catalog()
        for path, (dest, label) in routes.items():
            self.assertTrue((monitor.ROOT / path).is_file(), path)
            self.assertFalse(path.startswith(tuple(ANALYTICS_EXCLUDED_PREFIXES)), path)
            self.assertNotIn(path, PUBLIC_DOCUMENT_TRANSFORM_EXCLUSIONS)
            self.assertEqual(routes[dest], (dest, label))
        self.assertIn("01_Modulos_Clinicos/TCE_Grave_CRASH/index.html", routes)
        self.assertEqual(routes["questoes/temi_simulado_2026.html"], routes["questoes/index.html"])
        self.assertEqual(routes["jornal-360/leitura/2026-12-08/index.html"], routes["jornal-360/index.html"])
        self.assertEqual(routes["24_Semiologia/Atlas/index.html"], routes["24_Semiologia/index.html"])

    def test_duplicate_group_membership_is_rejected(self):
        config = json.loads((monitor.ROOT / "data/site-analytics.json").read_text())
        config["dailyGroups"]["index.html"] = ["questoes/temi_simulado_2026.html"]
        with patch.object(monitor.Path, "read_text", return_value=json.dumps(config)):
            with self.assertRaisesRegex(ValueError, "repetida"):
                monitor.catalog()

    def test_boundaries_404_and_lag(self):
        read = Mock(side_effect=[55, 2])
        self.assertEqual(monitor.day_count(read, DAY, "TOTAL"), 53)
        self.assertEqual([c.args for c in read.call_args_list], [("TOTAL", DAY, END), ("TOTAL", END, END)])
        self.assertEqual(monitor.day_count(Mock(side_effect=[7, None]), DAY, "path"), 7)
        self.assertIsNone(monitor.day_count(Mock(return_value=None), DAY, "path"))
        with self.assertRaises(ValueError):
            monitor.day_count(Mock(side_effect=[7, 8]), DAY, "path")

    def test_404_is_conditional_and_redirect_denied(self):
        counter = monitor.Counter()
        for status, body, error in [
            (404, b'{"count":"0","count_unique":"0"}', None),
            (404, b'{"count":"1","count_unique":"1"}', ValueError),
            (404, b'not a counter', ValueError),
            (403, b'{}', RuntimeError),
            (302, b'{}', RuntimeError),
        ]:
            counter.next_read = 0
            failure = HTTPError("https://example.invalid", status, "missing", {}, io.BytesIO(body))
            counter.opener.open = Mock(side_effect=failure)
            if error:
                with self.assertRaises(error):
                    counter(monitor.PREFIX, DAY, END)
            else:
                self.assertIsNone(counter(monitor.PREFIX, DAY, END))
            request = counter.opener.open.call_args.args[0]
            self.assertNotIn("Authorization", request.headers)
            self.assertIn("goatcounter.com/counter/%2Faldenirmed89%2F.json", request.full_url)

    def test_event_separated_and_blog_grouped_without_duplicate_alias(self):
        routes = {"index.html": HOME, monitor.BLOG: BLOG, "blog-plantao/a/index.html": BLOG}
        read = source({
            ("TOTAL", DAY): 41, ("TOTAL", END): 3, (monitor.EVENT, DAY): 14, (monitor.EVENT, END): 1,
            (monitor.PREFIX, DAY): 7, (monitor.PREFIX + "index.html", DAY): 7,
            (monitor.PREFIX + "blog-plantao/", DAY): 5, (monitor.PREFIX + "blog-plantao/a/index.html", DAY): 6,
        })
        data = monitor.report(DAY, read, routes)
        self.assertEqual((data["visitors"], data["visits"]), (13, 25))
        self.assertEqual(data["coverage"], {"observed": 3, "monitored": 3})
        self.assertEqual(data["sections"], [
            {"path": monitor.BLOG, "label": BLOG[1], "visits": 11},
            {"path": HOME[0], "label": HOME[1], "visits": 7},
        ])
        self.assertNotIn("blog-plantao/a/", json.dumps(data))
        self.assertIn("Blog de Plantão", monitor.summary(data))

    def test_coverage_before_installation_and_empty_intervals(self):
        for delta, event, visits in [(-1, 9, 18), (0, 6, 12), (1, None, 18)]:
            day = monitor.INSTALL + timedelta(days=delta)
            data = monitor.report(day, source({("TOTAL", day): 18, (monitor.EVENT, day): event}), {"index.html": HOME})
            self.assertIsNone(data["visitors"])
            self.assertEqual(data["visits"], visits)
            self.assertEqual(data["sections"], [])
            self.assertEqual(data["coverage"]["observed"], 0)

    def test_incomplete_total_does_not_publish(self):
        for values in [{}, {("TOTAL", DAY): 3, (monitor.EVENT, DAY): 4},
                       {("TOTAL", DAY): 3, (monitor.PREFIX, DAY): 4}]:
            with self.assertRaises(ValueError):
                monitor.report(DAY, source(values), {"index.html": HOME})

    def test_missing_files_are_retried(self):
        api = Mock(side_effect=[{"object": {"sha": "previous"}}, {"tree": {"sha": "root"}},
                                {"tree": [{"path": "2026-12-20.json", "type": "blob"}]}])
        self.assertEqual(monitor.scheduled_days(END, api), [DAY, date(2026, 12, 19)])
        self.assertEqual(monitor.scheduled_days(monitor.INSTALL, Mock(return_value=None)), [date(2026, 12, 19)])

    def test_second_schedule_stops_when_yesterday_is_published(self):
        workflow = (monitor.ROOT / ".github/workflows/audiencia-diaria.yml").read_text()
        for cron in ("17 10 * * *", "37 12 * * *"):
            self.assertIn(f"cron: '{cron}'", workflow)
        self.assertIn("cancel-in-progress: false", workflow)
        for previous in ([], [{"path": "2026-12-20.json", "type": "blob"}]):
            api = Mock(side_effect=[{"object": {"sha": "previous"}}, {"tree": {"sha": "root"}},
                                    {"tree": previous + [{"path": "2026-12-21.json", "type": "blob"}]}])
            self.assertEqual(monitor.scheduled_days(END, api), [])
        api = Mock(side_effect=[{"object": {"sha": "previous"}}, {"tree": {"sha": "root"}},
                                {"truncated": True, "tree": []}])
        with self.assertRaisesRegex(ValueError, "incompleto"):
            monitor.scheduled_days(END, api)

    def test_scheduled_skip_collects_nothing_but_manual_refresh_still_works(self):
        env = dict(GITHUB_REPOSITORY=monitor.REPO, GITHUB_REF="refs/heads/main",
                   GITHUB_TOKEN="offline-test", GITHUB_STEP_SUMMARY="summary.md")
        for event in ("schedule", "workflow_dispatch"):
            with patch.dict(monitor.os.environ, dict(env, GITHUB_EVENT_NAME=event), clear=True), \
                 patch.object(monitor.sys, "argv", ["test", "--publish"]), \
                 patch.object(monitor, "scheduled_days", return_value=[]) as select, \
                 patch.object(monitor, "Counter") as counter, patch.object(monitor, "catalog") as routes, \
                 patch.object(monitor, "report") as read, patch.object(monitor, "save") as save, \
                 patch.object(monitor, "summary", return_value="OK"), patch("builtins.open") as stream:
                monitor.main()
                if event == "schedule":
                    select.assert_called_once()
                    self.assertIn("já publicado", stream.return_value.__enter__.return_value.write.call_args.args[0])
                    for step in (counter, routes, read, save):
                        step.assert_not_called()
                else:
                    select.assert_not_called()
                    read.assert_called_once()
                    save.assert_called_once_with([read.return_value])

    def test_no_repository_token_outside_publish(self):
        with patch.dict(monitor.os.environ, {}, clear=True), patch.object(monitor.sys, "argv", ["test", "--publish"]):
            with self.assertRaises(RuntimeError):
                monitor.main()

    def test_aggregates_only_no_force_and_never_use_main_tree(self):
        report = monitor.report(DAY, source({("TOTAL", DAY): 13}), {"index.html": HOME})
        for existing in [False, True]:
            outputs = ([{"object": {"sha": "previous"}}, {"tree": {"sha": "old"}}] if existing else [None])
            api = Mock(side_effect=outputs + [{"sha": "tree"}, {"sha": "new"}, {}, {"object": {"sha": "new"}}])
            monitor.save([report], api)
            calls = api.call_args_list
            self.assertEqual(calls[0].args[0], "ref/heads/audiencia-diaria")
            tree = calls[-4].args[1]
            self.assertEqual(tree.get("base_tree"), "old" if existing else None)
            self.assertEqual([x["path"] for x in tree["tree"]], ["2026-12-21.json"])
            self.assertEqual(json.loads(tree["tree"][0]["content"]), report)
            self.assertEqual(calls[-3].args[1]["parents"], ["previous"] if existing else [])
            if existing:
                self.assertEqual(calls[-2].args, ("refs/heads/audiencia-diaria", {"sha": "new", "force": False}))
            else:
                self.assertEqual(calls[-2].args, ("refs", {"ref": "refs/heads/audiencia-diaria", "sha": "new"}))


if __name__ == "__main__":
    unittest.main()
