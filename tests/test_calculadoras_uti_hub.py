#!/usr/bin/env python3
"""Contrato do hub de Calculadoras UTI (modo plantão).

1. Fórmulas: o bloco CalcMath é executado no Node e comparado com valores de
   referência calculados à mão (as fórmulas da versão PRO anterior não mudam).
2. Estrutura: grupos por sistema, busca, filtros, favoritas/recentes, peso global,
   cálculo ao digitar e rotas legadas preservadas.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
HUB = ROOT / "03_Calculadoras_E_Apps/index.html"

CASES = r"""
const M = CalcMath;
const out = {
  nora: M.infusion(0.1,'mcgkgmin',70,4,'mg',50).rate,
  vaso: M.infusion(0.03,'uimin',NaN,20,'UI',100).rate,
  mida: M.infusion(0.05,'mgkgh',70,50,'mg',50).rate,
  fenta: M.infusion(1,'mcgkgh',70,2500,'mcg',50).rate,
  ntg: M.infusion(10,'mcgmin',NaN,50,'mg',250).rate,
  morfina: M.infusion(2,'mgh',NaN,50,'mg',50).rate,
  incompat: M.infusion(0.03,'uimin',NaN,20,'mg',100).rate,
  insUh: M.insulin('uh',NaN,2,100,100).rate,
  insUkgh: M.insulin('ukgh',70,0.1,100,100).rate,
  pbwM: M.pbw('M',170), pbwF: M.pbw('F',160),
  mech: M.mechanics(420,24,26,10,32),
  pf: M.pfRatio(80,40), pfDecimal: M.pfRatio(80,0.4), sf: M.sfRatio(94,40),
  abMet: M.acidBase(7.25,30,14), abMetResp: M.acidBase(7.25,40,17),
  abRespAc: M.acidBase(7.25,60,26), abMetAlk: M.acidBase(7.50,45,34),
  abRespAlk: M.acidBase(7.50,30,22), abNormal: M.acidBase(7.40,40,24),
  crclM: M.crcl('M',65,70,1.4), crclF: M.crcl('F',65,70,1.4), band: M.crclBand(52),
  ag: M.anionGap(140,100,12,2.5,180), agNoAlb: M.anionGap(140,104,24,NaN,NaN),
  kcl: M.electrolyteRate(10,20,100).rate,
  map: M.map(90,50), si: M.shockIndex(110,90),
  gcs: M.gcs(3,4,5), gcsT: M.gcs(2,'T',4),
  naGlic: M.naGlucose(128,600), osm: M.osmolarity(140,180,60),
  actM: M.actClassic(70,'M','adulto'), actIdosaF: M.actClassic(60,'F','idoso'),
  watsonM: M.actWatson('M',65,170,70),
  am: M.adrogue(118,124,513,0,42), amWrong: M.adrogue(118,124,0,0,42), amHiper: M.adrogue(160,150,0,0,35),
  fwd: M.freeWaterDeficit(42,160), w10: M.waterToLower(42,160,10),
  prep3: M.naclPrep('3',250,'20'), prep045: M.naclPrep('0.45',500,'09'), prepBad: M.naclPrep('3',250,'09'),
  ca: M.caCorrected(7.8,2.3), kclPrep: M.kcl(20,'191',250,2), mg: M.mgso4(2,'50',100,1),
  kb: [M.kBand(2.4)[0], M.kBand(3.2)[0], M.kBand(4)[0], M.kBand(6.7)[0]]
};
process.stdout.write(JSON.stringify(out, (k,v) => (typeof v === 'number' && !Number.isFinite(v)) ? 'NaN' : v));
"""


def extract_calc_math(source: str) -> str:
    start = source.index("/* CALC_MATH_START")
    end = source.index("/* CALC_MATH_END */")
    return source[start:end]


class _CalcMathRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        node = shutil.which("node")
        if not node:
            raise unittest.SkipTest("node indisponível")
        script = extract_calc_math(HUB.read_text(encoding="utf-8")) + CASES
        result = subprocess.run(
            [node, "-e", script], capture_output=True, text=True, timeout=30, check=True
        )
        cls.r = json.loads(result.stdout)


class CalcMathReferenceTests(_CalcMathRun):

    def test_infusions_match_hand_calculation(self) -> None:
        self.assertAlmostEqual(self.r["nora"], 5.25)   # 0,1×70×60 / 80 mcg/mL
        self.assertAlmostEqual(self.r["vaso"], 9.0)    # 0,03×60 / 0,2 UI/mL
        self.assertAlmostEqual(self.r["mida"], 3.5)    # 0,05×70 / 1 mg/mL
        self.assertAlmostEqual(self.r["fenta"], 1.4)   # 1×70 / 50 mcg/mL
        self.assertAlmostEqual(self.r["ntg"], 3.0)     # 10×60 / 200 mcg/mL
        self.assertAlmostEqual(self.r["morfina"], 2.0)
        self.assertEqual(self.r["incompat"], "NaN")
        self.assertAlmostEqual(self.r["insUh"], 2.0)
        self.assertAlmostEqual(self.r["insUkgh"], 7.0)
        self.assertAlmostEqual(self.r["kcl"], 50.0)

    def test_ventilation_and_oxygenation(self) -> None:
        self.assertAlmostEqual(self.r["pbwM"], 66.016)
        self.assertAlmostEqual(self.r["pbwF"], 52.416)
        mech = self.r["mech"]
        self.assertAlmostEqual(mech["ve"], 10.08)
        self.assertAlmostEqual(mech["dp"], 16)
        self.assertAlmostEqual(mech["cstat"], 26.25)
        self.assertAlmostEqual(mech["res"], 6)
        self.assertAlmostEqual(self.r["pf"]["pf"], 200)
        self.assertEqual(self.r["pf"]["sev"], "moderada")
        self.assertAlmostEqual(self.r["pfDecimal"]["pf"], 200)
        self.assertAlmostEqual(self.r["sf"], 235)

    def test_acid_base_primary_disorder_and_compensation(self) -> None:
        met = self.r["abMet"]
        self.assertEqual(met["disorder"], "Acidose metabólica")
        self.assertAlmostEqual(met["expected"]["low"], 27)  # Winter 29 ± 2
        self.assertAlmostEqual(met["expected"]["high"], 31)
        self.assertEqual(met["compare"], "within")
        self.assertEqual(self.r["abMetResp"]["compare"], "above")
        resp = self.r["abRespAc"]
        self.assertEqual(resp["disorder"], "Acidose respiratória")
        self.assertAlmostEqual(resp["expected"]["acute"], 26)
        self.assertAlmostEqual(resp["expected"]["chronic"], 31)
        self.assertEqual(resp["compare"], "within")
        self.assertIn("aguda", resp["comment"])
        alk = self.r["abMetAlk"]
        self.assertEqual(alk["disorder"], "Alcalose metabólica")
        self.assertAlmostEqual(alk["expected"]["low"], 42.8)  # 0,7×34+21 ± 2
        self.assertEqual(alk["compare"], "within")
        ralk = self.r["abRespAlk"]
        self.assertEqual(ralk["disorder"], "Alcalose respiratória")
        self.assertAlmostEqual(ralk["expected"]["acute"], 22)
        self.assertAlmostEqual(ralk["expected"]["chronic"], 20)
        self.assertEqual(self.r["abNormal"]["compare"], "normal")

    def test_renal_anion_gap_and_hemodynamics(self) -> None:
        self.assertAlmostEqual(self.r["crclM"], 52.0833333, places=4)
        self.assertAlmostEqual(self.r["crclF"], 52.0833333 * 0.85, places=4)
        self.assertEqual(self.r["band"], "45–59 (G3a)")
        ag = self.r["ag"]
        self.assertAlmostEqual(ag["ag"], 28)
        self.assertAlmostEqual(ag["agc"], 31.75)
        self.assertAlmostEqual(ag["osm"], 290)
        self.assertAlmostEqual(ag["delta"], 19.75 / 12)
        self.assertEqual(self.r["agNoAlb"]["delta"], "NaN")  # AG 12 e HCO3 24: sem Δ/Δ
        self.assertAlmostEqual(self.r["map"], 190 / 3)
        self.assertAlmostEqual(self.r["si"], 110 / 90)
        self.assertEqual(self.r["gcs"]["sum"], 12)
        self.assertEqual(self.r["gcs"]["sev"], "moderado")
        self.assertEqual(self.r["gcsT"]["text"], "6T")


class HydroelectrolyteReferenceTests(_CalcMathRun):
    """Mesmas fórmulas da página calculadoras/sodio-disnatremia.html + novas."""

    def test_sodium_tools(self) -> None:
        self.assertAlmostEqual(self.r["naGlic"]["katz"], 128 + 1.6 * 5)
        self.assertAlmostEqual(self.r["naGlic"]["hillier"], 128 + 2.4 * 5)
        self.assertAlmostEqual(self.r["osm"]["eff"], 290)
        self.assertAlmostEqual(self.r["osm"]["total"], 300)
        self.assertAlmostEqual(self.r["actM"], 42)
        self.assertAlmostEqual(self.r["actIdosaF"], 27)
        self.assertAlmostEqual(self.r["watsonM"], 2.447 - 0.09516 * 65 + 0.1074 * 170 + 0.3362 * 70)
        am = self.r["am"]
        self.assertAlmostEqual(am["delta1L"], 395 / 43)          # (513 − 118) / (42 + 1)
        self.assertAlmostEqual(am["ml"], 6 / (395 / 43) * 1000)
        self.assertTrue(am["direction"])
        self.assertFalse(self.r["amWrong"]["direction"])
        self.assertEqual(self.r["amWrong"]["ml"], "NaN")
        self.assertAlmostEqual(self.r["amHiper"]["delta1L"], -160 / 36)
        self.assertAlmostEqual(self.r["fwd"], 42 * (160 / 140 - 1))
        self.assertAlmostEqual(self.r["w10"], 42 * (160 / 150 - 1))

    def test_preparations_and_ions(self) -> None:
        p3 = self.r["prep3"]
        self.assertAlmostEqual(p3["v1"], 37.5)
        self.assertAlmostEqual(p3["vdil"], 212.5)
        self.assertAlmostEqual(p3["mEq"], 7.5 * 17.1)
        self.assertAlmostEqual(p3["naPerL"], 513)
        self.assertAlmostEqual(self.r["prep045"]["v1"], 250)
        self.assertFalse(self.r["prepBad"]["ok"])
        self.assertAlmostEqual(self.r["ca"]["mgdl"], 9.16)
        self.assertAlmostEqual(self.r["ca"]["mmol"], 2.29)
        k = self.r["kclPrep"]
        self.assertAlmostEqual(k["mlConc"], 20 / (191 / 74.55))  # ≈ 7,8 mL
        self.assertAlmostEqual(k["mEqPerH"], 10)
        self.assertAlmostEqual(k["mEqPerL"], 20 / (250 + k["mlConc"]) * 1000)
        mg = self.r["mg"]
        self.assertAlmostEqual(mg["mlConc"], 4)
        self.assertAlmostEqual(mg["mEq"], 16.24)
        self.assertAlmostEqual(mg["mlh"], 104)
        self.assertEqual(self.r["kb"], ["Hipocalemia grave", "Hipocalemia leve", "K⁺ normal", "Hipercalemia grave"])


class HubStructureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.source = HUB.read_text(encoding="utf-8")

    def test_groups_by_system_and_filters(self) -> None:
        for group in ("drogas", "hemo", "vent", "hidro", "renal", "neuro", "scores"):
            self.assertIn(f'data-group="{group}"', self.source)
            self.assertIn(f'data-filter="{group}"', self.source)
        for marker in ('data-filter="fav"', 'data-filter="recent"', 'id="calcSearch"', 'id="globalPeso"'):
            self.assertIn(marker, self.source)

    def test_every_tool_has_star_and_live_calc(self) -> None:
        tool_ids = re.findall(r'<div class="tool(?: tool-link)?" id="([^"]+)"', self.source)
        self.assertGreaterEqual(len(tool_ids), 25)
        self.assertEqual(len(tool_ids), len(set(tool_ids)))
        self.assertEqual(self.source.count("data-star"), len(tool_ids) + self.source.count("[data-star]"))
        inline = [t for t in tool_ids if t.startswith("t-")]
        for tool_id in inline:
            self.assertIn(f"'{tool_id}':", self.source, tool_id)
        self.assertNotIn('onclick="calc', self.source)  # sem botão "Calcular": cálculo ao digitar

    def test_local_storage_holds_only_ids_and_weight_stays_in_session(self) -> None:
        self.assertIn("const STORE_KEY='antigravity:calc-uti:v1'", self.source)
        self.assertIn("sessionStorage.setItem(PESO_KEY", self.source)
        self.assertNotIn("localStorage.setItem(PESO_KEY", self.source)

    def test_linked_tools_exist(self) -> None:
        for href in re.findall(r'<div class="tool tool-link"[^>]*>\s*<a href="([^"#]+)', self.source):
            self.assertTrue((HUB.parent / href).resolve().is_file(), href)

    def test_legacy_routes_still_redirect_here(self) -> None:
        for legacy in ("calculadoras/index.html", "03_Calculadoras_UTI/index.html"):
            self.assertIn("03_Calculadoras_E_Apps/index.html", (ROOT / legacy).read_text(encoding="utf-8"))
        for anchor in ('id="calculadoras"', 'id="mapa"', 'id="seguranca"'):
            self.assertIn(anchor, self.source)


if __name__ == "__main__":
    unittest.main()
