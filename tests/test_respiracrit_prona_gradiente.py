#!/usr/bin/env python3
"""Corte único de prona (P/F <150) e gradiente A-a negativo no RespiraCrit."""

from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RESPIRACRIT = ROOT / "01_Modulos_Clinicos/Ventilacao_Mecanica/respiracrit.html"


class RespiraCritProneAndGradientTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.source = RESPIRACRIT.read_text(encoding="utf-8")

    def test_prone_cutoff_is_150_everywhere(self) -> None:
        for expected in (
            "if(pf<150) actions.push('P/F <150: considerar PRONA",
            "${pf<150?'<li>P/F &lt;150 com PEEP ≥5: iniciar protocolo de PRONA",
            "if(pf<150) items.push({ok:true,text:'✅ PRONA indicada (P/F <150)",
            "if(pf<150 && hrs<16)",
            "<td>P/F &lt;150 com PEEP ≥5</td>",
        ):
            self.assertIn(expected, self.source)
        for line in self.source.splitlines():
            if "PRONA" in line:
                self.assertNotRegex(line, r"P/F (?:<|&lt;)\s?(?:100|200)")

    def test_negative_gradient_is_not_shown_and_blocks_weaning(self) -> None:
        self.assertIn("const aaInvalid = aa_grad < 0;", self.source)
        self.assertIn("metricCard(aaInvalid?'—':aa_grad", self.source)
        self.assertLess(
            self.source.index("} else if(aaInvalid) {"),
            self.source.index("level='deescalate';"),
        )

    def test_protocol_only_with_ards(self) -> None:
        self.assertIn("if(stage.startsWith('SARA')) {", self.source)
        self.assertNotIn("stage.includes('SARA')", self.source)
        self.assertIn("proto.innerHTML='';", self.source)


if __name__ == "__main__":
    unittest.main()
