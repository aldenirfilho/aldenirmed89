"""Validade clínica: sem revisão médica registrada, a página nunca aparece como válida."""

import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts_admin"))
import build_public_site as builder  # noqa: E402

REGISTRO = json.loads((ROOT / "data/validade-clinica.json").read_text(encoding="utf-8"))
MESES = {"dose": 6, "conduta": 12}


class ValidadeClinicaTest(unittest.TestCase):
    def texto(self, hoje=date(2027, 3, 1), **campos):
        pagina = {"path": "a.html", "tipo": "dose", "revisado_em": "2026-08-31", "revisor": "x", "fonte": "y", **campos}
        return builder.clinical_validity_text(pagina, MESES, hoje)

    def test_registro_aponta_para_paginas_existentes(self):
        caminhos = [p["path"] for p in REGISTRO["paginas"]]
        self.assertEqual(len(caminhos), len(set(caminhos)))
        for caminho in caminhos:
            self.assertTrue((ROOT / caminho).is_file(), caminho)

    def test_estado_depende_de_data_revisor_e_fonte(self):
        self.assertIn("vencida em 28/02/2027", self.texto())
        self.assertIn("válida até 28/02/2027", self.texto(hoje=date(2027, 2, 28)))
        self.assertIn("válida até 31/08/2027", self.texto(tipo="conduta"))
        for campo in ("revisado_em", "revisor", "fonte"):
            self.assertIn("Sem revisão médica", self.texto(**{campo: None}))
        with self.assertRaises(ValueError):
            self.texto(revisado_em="2030-01-01")

    def test_injeta_uma_vez_no_topo(self):
        with tempfile.TemporaryDirectory() as pasta:
            site = Path(pasta)
            pagina = site / REGISTRO["paginas"][0]["path"]
            pagina.parent.mkdir(parents=True)
            pagina.write_text("<html><body class='a'><h1>x</h1></body></html>", encoding="utf-8")
            self.assertEqual(builder.inject_clinical_validity(ROOT, site), 1)
            self.assertEqual(builder.inject_clinical_validity(ROOT, site), 0)
            html = pagina.read_text(encoding="utf-8")
            self.assertLess(html.index("validade-clinica-360x"), html.index("<h1>"))


if __name__ == "__main__":
    unittest.main()
