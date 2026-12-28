"""Módulo do ventilador VG70: contas de referência, paridade PT/EN e integração."""

from __future__ import annotations

import json
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VENT = ROOT / "01_Modulos_Clinicos/Ventilacao_Mecanica"
VG70 = VENT / "vg70"


def run_core(expression: str):
    script = f"const c=require({json.dumps(str(VG70 / 'vg70-core.js'))});console.log(JSON.stringify({expression}))"
    return json.loads(subprocess.run(["node", "-e", script], check=True, capture_output=True, text=True).stdout)


@unittest.skipUnless(shutil.which("node"), "Node ausente")
class Vg70CoreTests(unittest.TestCase):
    def test_predicted_body_weight(self) -> None:
        self.assertAlmostEqual(run_core("c.pbw('M',170)"), 66.0, delta=0.05)
        self.assertAlmostEqual(run_core("c.pbw('F',160)"), 52.4, delta=0.05)
        self.assertIsNone(run_core("c.pbw('M',NaN)"))

    def test_mechanics_use_total_peep(self) -> None:
        result = run_core("c.mechanics({vt:400,ppeak:35,pplat:25,peep:8,peepi:2,flow:60})")
        self.assertEqual(result["dp"], 15)
        self.assertAlmostEqual(result["cstat"], 26.67, places=1)
        self.assertEqual(result["raw"], 10)

    def test_missing_values_never_become_numbers(self) -> None:
        self.assertIsNone(run_core("c.mechanics({vt:400,pplat:NaN,peep:5})")["dp"])
        self.assertIsNone(run_core("c.powerVCV({f:20,vt:400,ppeak:30,pplat:NaN,peep:5})"))
        self.assertIsNone(run_core("c.rateForPaco2({f:20,paco2:NaN,target:40})"))
        self.assertIsNone(run_core("c.plan({sex:'M',height:NaN})"))

    def test_mechanical_power(self) -> None:
        # 0,098 × 20 × 0,4 × (30 − 15/2) = 17,64 J/min
        self.assertAlmostEqual(run_core("c.powerVCV({f:20,vt:400,ppeak:30,pplat:25,peep:10})"), 17.64, places=2)
        # 0,098 × 20 × 0,4 × (10 + 15) = 19,6 J/min
        self.assertAlmostEqual(run_core("c.powerPCV({f:20,vt:400,pinsp:15,peep:10})"), 19.6, places=2)

    def test_rate_for_target_paco2(self) -> None:
        self.assertEqual(run_core("c.rateForPaco2({f:20,paco2:70,target:50})")["f"], 28)
        capped = run_core("c.rateForPaco2({f:30,paco2:90,target:40})")
        self.assertEqual(capped["f"], 35)
        self.assertTrue(capped["capped"])

    def test_low_peep_table(self) -> None:
        expected = {30: 5, 40: 5, 50: 8, 60: 10, 70: 10, 80: 14, 90: 14, 100: 18}
        for fio2, peep in expected.items():
            self.assertEqual(run_core(f"c.peepFromFio2({fio2})"), peep)

    def test_plan_is_protective_in_every_scenario(self) -> None:
        plans = run_core(
            "Object.keys(c.SCENARIOS).flatMap(s=>['VCV','PCV'].flatMap(m=>[150,170,195].map(h=>"
            "c.plan({sex:'F',height:h,scenario:s,mode:m,hco3:10}))))"
        )
        for plan in plans:
            with self.subTest(scenario=plan["scenario"], mode=plan["mode"]):
                self.assertLessEqual(plan["vt"] / plan["pbw"], plan["mlkg"] + 1e-9)
                self.assertLessEqual(plan["mlkg"], 8)
                self.assertGreater(plan["te"], 0)
                self.assertLessEqual(plan["pinsp"] + plan["peep"], 30)
        self.assertIsNone(run_core("c.plan({sex:'M',height:100})"))

    def test_cylinder_autonomy(self) -> None:
        result = run_core("c.cylinder({liters:3,bar:150,mv:8,o2:100,extra:2})")
        self.assertEqual(result["gas"], 360)
        self.assertEqual(result["minutes"], 36)
        self.assertEqual(result["safeMinutes"], 18)

    def test_every_text_exists_in_both_languages(self) -> None:
        script = (
            f"const c=require({json.dumps(str(VG70 / 'vg70-content.js'))});const pt=/[ãõçáéíóúâêô]/i;const bad=[];"
            "const walk=(x,p)=>{if(Array.isArray(x)&&x.length===2&&x.every(y=>typeof y==='string')){"
            "if(!x[0].trim()||!x[1].trim())bad.push(p);return}"
            "if(x&&typeof x==='object')for(const k in x)walk(x[k],p+'.'+k)};walk(c,'c');console.log(JSON.stringify(bad))"
        )
        out = subprocess.run(["node", "-e", script], check=True, capture_output=True, text=True).stdout
        self.assertEqual(json.loads(out), [])


class Vg70IntegrationTests(unittest.TestCase):
    def test_pages_and_home_links(self) -> None:
        self.assertIn('lang="pt-BR"', (VG70 / "index.html").read_text(encoding="utf-8"))
        self.assertIn('lang="en"', (VG70 / "en/index.html").read_text(encoding="utf-8"))
        route = "01_Modulos_Clinicos/Ventilacao_Mecanica/vg70/"
        self.assertIn(f'href="{route}index.html"', (ROOT / "index.html").read_text(encoding="utf-8"))
        self.assertIn(f'href="{route}en/index.html"', (ROOT / "en/index.html").read_text(encoding="utf-8"))

    def test_both_apps_reuse_the_same_core(self) -> None:
        crit = (VENT / "respiracrit.html").read_text(encoding="utf-8")
        sense = (VENT / "respirasense/index.html").read_text(encoding="utf-8")
        worker = (VENT / "respirasense/sw.js").read_text(encoding="utf-8")
        for script in ("vg70-core.js", "vg70-mini.js"):
            self.assertIn(f"vg70/{script}", crit)
            self.assertIn(f"../vg70/{script}", sense)
            self.assertIn(f"../vg70/{script}", worker)

    def test_canonical_markdown_is_filled(self) -> None:
        source = (ROOT / "12_VG70/VG70.md").read_text(encoding="utf-8")
        self.assertTrue(source.startswith("---\n"))
        self.assertGreaterEqual(source.count("### Flashcard "), 10)
        self.assertGreaterEqual(source.count("### Questão "), 5)


if __name__ == "__main__":
    unittest.main()
