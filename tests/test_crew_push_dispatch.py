"""Verifica o fluxo de avisos sem rede, credenciais ou entregas reais."""
from contextlib import redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
import textwrap
import unittest
from unittest.mock import MagicMock, patch

WORKFLOW = (Path(__file__).resolve().parents[1] / ".github/workflows/avisos-360x.yml").read_text()
CODE = textwrap.dedent(WORKFLOW.split("python3 -I - <<'PY'\n", 1)[1]).rsplit("\nPY", 1)[0]
SOURCE = json.dumps({"revision": "a" * 40, "schemaVersion": 1,
                     "generatedAt": "2026-12-20T17:00:00Z", "items": []}).encode()
MORE = b'{"ok":true,"accepted":1,"failed":2,"remaining":true,"extra":"privado"}'
END = b'{"ok":true,"accepted":2,"failed":0,"remaining":false}'


class PushDispatchTest(unittest.TestCase):
    def run_flow(self, replies, fail=False, token="valor-local-inventado"):
        connections = []
        for status, content in replies:
            connection = MagicMock()
            response = connection.getresponse.return_value
            response.status = status
            response.read.return_value = content
            connections.append(connection)
        out = StringIO()
        with patch.dict(os.environ, {"DISPATCH": token}, clear=True), \
             patch("http.client.HTTPSConnection", side_effect=connections) as transport, \
             redirect_stdout(out):
            if fail:
                with self.assertRaises(SystemExit) as err:
                    exec(CODE, {})
                self.assertNotIn("valor-local-inventado", str(err.exception))
                self.assertNotIn("privado", str(err.exception))
            else:
                exec(CODE, {})
            self.assertEqual(transport.call_count, len(replies))
            for client in connections:
                client.close.assert_called_once()
        self.assertNotIn("valor-local-inventado", out.getvalue())
        self.assertNotIn("privado", out.getvalue())
        return connections, transport.call_args_list, out.getvalue()

    def test_only_approved_triggers_and_no_checkout(self):
        for value in ("permissions: {}", "11,41 * * * *", "workflow_dispatch:",
                      "github.ref == 'refs/heads/main'", "github.event.workflow_run.event == 'push'",
                      "github.event.workflow_run.conclusion == 'success'",
                      "github.event.workflow_run.head_repository.full_name == github.repository",
                      "secrets.ALDENIRMED_PUSH_DISPATCH"):
            self.assertIn(value, WORKFLOW)
        self.assertNotIn("uses:", WORKFLOW)

    def test_static_targets_and_unmodified_feed(self):
        clients, calls, log = self.run_flow([(200, SOURCE), (200, MORE), (200, END)])
        self.assertEqual(calls[0].args[0], "aldenirfilho.github.io")
        self.assertEqual(clients[0].request.call_args.args,
                         ("GET", "/aldenirmed89/18_Centro_Tripulacao/feeds/atualizacoes.json"))
        self.assertNotIn("Authorization", clients[0].request.call_args.kwargs["headers"])
        for call, client in zip(calls[1:], clients[1:]):
            self.assertEqual(call.args[0], "associados-aldenirmed-360x.aldenirmed.chatgpt.site")
            req = client.request.call_args
            self.assertEqual(req.args, ("POST", "/api/entregar"))
            self.assertEqual(req.kwargs["body"], SOURCE)
            self.assertEqual(req.kwargs["headers"]["Authorization"], "Bearer valor-local-inventado")
        self.assertIn("Lotes 2 · Aceitos 3 · Falhas 2 · Há mais lotes 0", log)

    def test_limits_and_invalid_responses(self):
        self.assertIn("Lotes 8", self.run_flow([(200, SOURCE)] + [(200, MORE)] * 8)[2])
        self.run_flow([], fail=True, token="")
        for reply in [(301, b""), (200, b"{}"), (200, b" " * (256 * 1024) + SOURCE)]:
            self.run_flow([reply], fail=True)
        for reply in [(307, END), (500, b"privado"), (401, b""), (200, b"{}"),
                      (200, END.replace(b"true", b"false")), (200, END.replace(b"2", b"-1")),
                      (200, END.replace(b"false", b"0")), (200, MORE + b" " * 4096)]:
            self.run_flow([(200, SOURCE), reply], fail=True)
