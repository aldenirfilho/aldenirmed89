/* VG70 360X — cálculos puros (sem DOM). Usado pelo módulo VG70, RespiraCrit e RespiraSense.
   Faixas e padrões de fábrica: manual do usuário Aeonmed VG70 (V01.04 e V01.14), tabela 6-1 e seção 6.3.2, paciente adulto invasivo.
   Testes: tests/test_vg70_module.py. */
(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.VG70Core = api;
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  // tiV: Ti mais curto em VCV, para o fluxo médio não ficar baixo demais
  // min, max e padrão de fábrica (adulto, invasivo)
  const RANGES = {
    vt: { min: 50, max: 2000, def: 400, step: 10, unit: "mL" },
    f: { min: 1, max: 80, def: 15, step: 1, unit: "rpm" },
    fsimv: { min: 1, max: 40, def: 10, step: 1, unit: "rpm" },
    peep: { min: 0, max: 35, def: 5, step: 1, unit: "cmH₂O" },
    o2: { min: 21, max: 100, def: 40, step: 1, unit: "%" },
    pinsp: { min: 5, max: 70, def: 20, step: 1, unit: "cmH₂O" },
    psupp: { min: 0, max: 70, def: 0, step: 1, unit: "cmH₂O" },
    ti: { min: 0.2, max: 9, def: 1, step: 0.05, unit: "s" },
    tp: { min: 0, max: 4, def: 0, step: 0.1, unit: "s" },
    tslope: { min: 0, max: 2, def: 0.1, step: 0.05, unit: "s" },
    flowTrig: { min: 0.5, max: 20, def: 2, step: 0.5, unit: "L/min" },
    pressTrig: { min: -20, max: 0, def: -3, step: 1, unit: "cmH₂O" },
    esens: { min: 5, max: 80, def: 25, step: 5, unit: "%" },
    height: { min: 60, max: 260, def: 150, step: 1, unit: "cm" }
  };
  const ALARM_RANGES = {
    pawHigh: { min: 5, max: 80, def: 40 },
    pawLow: { min: 1, max: 60, def: 5 },
    mvHigh: { min: 1, max: 60, def: 30 },
    mvLow: { min: 0.1, max: 40, def: 1 },
    vteLow: { min: 5, max: 4000, def: 250 },
    peepHigh: { min: 1, max: 35, def: 10 },
    peepLow: { min: 1, max: 35, def: null },
    apnea: { min: 10, max: 60, def: 20 },
    fspontHigh: { min: 10, max: 80, def: null },
    volume: { min: 20, max: 100, def: 20 }
  };

  // Tabela ARDSNet de PEEP baixa: primeira PEEP listada para cada FiO₂
  const PEEP_LOW = [[30, 5], [40, 5], [50, 8], [60, 10], [70, 10], [80, 14], [90, 14], [100, 18]];

  const SCENARIOS = {
    normal: { mlkg: 7, f: 16, ti: 1.0, tiV: 0.8, peep: 5, o2: 40, esens: 25, paco2: [35, 45], spo2: [92, 96] },
    sdra: { mlkg: 6, f: 22, ti: 0.9, tiV: 0.7, peep: null, o2: 60, esens: 25, paco2: [40, 60], spo2: [92, 96] },
    obstrutivo: { mlkg: 6, f: 12, ti: 0.9, tiV: 0.6, peep: 5, o2: 40, esens: 40, paco2: [45, 65], spo2: [88, 92] },
    neuro: { mlkg: 7, f: 16, ti: 1.0, tiV: 0.8, peep: 5, o2: 40, esens: 25, paco2: [35, 45], spo2: [94, 98] },
    acidose: { mlkg: 8, f: 26, ti: 0.8, tiV: 0.7, peep: 5, o2: 40, esens: 25, paco2: null, spo2: [92, 96] }
  };

  const ok = (...v) => v.every(x => typeof x === "number" && Number.isFinite(x));
  const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
  const round = (v, step) => Number((Math.round(v / step) * step).toFixed(4));

  function pbw(sex, heightCm) {
    if (!ok(heightCm) || heightCm <= 0) return null;
    return (sex === "F" ? 45.5 : 50) + 0.91 * (heightCm - 152.4);
  }
  function timing(f, ti) {
    if (!ok(f, ti) || f <= 0 || ti <= 0) return null;
    const cycle = 60 / f, te = cycle - ti;
    return { cycle, te, ratio: te > 0 ? te / ti : null, inRange: te > 0 && ti / te >= 0.1 && ti / te <= 4 };
  }
  function peepFromFio2(o2) {
    if (!ok(o2)) return null;
    const row = PEEP_LOW.find(([fio2]) => o2 <= fio2);
    return row ? row[1] : 18;
  }
  function mechanics({ vt, ppeak, pplat, peep, peepi, flow }) {
    const out = { dp: null, cstat: null, cdyn: null, raw: null, tau: null };
    const peepTotal = ok(peep) ? peep + (ok(peepi) ? peepi : 0) : null;
    if (ok(pplat, peepTotal) && pplat > peepTotal) {
      out.dp = pplat - peepTotal;
      if (ok(vt) && vt > 0) out.cstat = vt / out.dp;
    }
    if (ok(ppeak, peepTotal, vt) && ppeak > peepTotal && vt > 0) out.cdyn = vt / (ppeak - peepTotal);
    if (ok(ppeak, pplat, flow) && flow > 0 && ppeak >= pplat) out.raw = (ppeak - pplat) / (flow / 60);
    if (ok(out.cstat, out.raw)) out.tau = out.raw * out.cstat / 1000;
    return out;
  }
  // VCV: 0,098·f·VT·(Ppico − ½ΔP). PCV: 0,098·f·VT·(PEEP + ΔPinsp).
  function powerVCV({ f, vt, ppeak, pplat, peep }) {
    if (!ok(f, vt, ppeak, pplat, peep) || pplat <= peep || ppeak < pplat) return null;
    return 0.098 * f * (vt / 1000) * (ppeak - (pplat - peep) / 2);
  }
  function powerPCV({ f, vt, pinsp, peep }) {
    return ok(f, vt, pinsp, peep) ? 0.098 * f * (vt / 1000) * (peep + pinsp) : null;
  }
  // PaCO₂ é inversamente proporcional à ventilação, com produção de CO₂ e espaço morto estáveis
  function rateForPaco2({ f, paco2, target, ti, tau }) {
    if (!ok(f, paco2, target) || f <= 0 || paco2 <= 0 || target <= 0) return null;
    const raw = f * paco2 / target, value = clamp(Math.round(raw), 6, 35);
    const t = ok(ti) ? timing(value, ti) : null;
    return { raw, f: value, capped: Math.round(raw) > 35, te: t ? t.te : null,
      trapping: !!(t && ok(tau) && t.te < 3 * tau) };
  }
  function pinspForVt({ pinsp, vte, target }) {
    return ok(pinsp, vte, target) && vte > 0 ? pinsp * target / vte : null;
  }
  function rsbi(f, vt) { return ok(f, vt) && vt > 0 ? f / (vt / 1000) : null; }

  // Turbina: o ar vem do ambiente; só a fração acima de 21% gasta o cilindro
  function cylinder({ liters, bar, reserveBar = 30, mv, o2, extra = 3 }) {
    if (!ok(liters, bar, reserveBar, mv, o2, extra) || liters <= 0 || mv <= 0) return null;
    const gas = Math.max(0, bar - reserveBar) * liters;
    const use = (mv + extra) * Math.max(0, (o2 - 21) / 79);
    return { gas, use, minutes: use > 0 ? gas / use : Infinity, safeMinutes: use > 0 ? gas / use / 2 : Infinity };
  }

  // Pulmão passivo de um compartimento, em regime estável
  function lung({ mode, vt, pinsp, f, ti, peep, c, r, pbwKg, vco2 = 200, vdExtra = 0 }) {
    const t = timing(f, ti);
    if (!t || !ok(c, r, peep) || t.te <= 0.05) return null;
    const tau = r * c / 1000, a = Math.exp(-ti / tau), b = Math.exp(-t.te / tau);
    let volume, trapped, ppeak, pplat, dp = null;
    if (mode === "VCV") {
      volume = vt; trapped = vt * b / (1 - b);
      pplat = peep + (trapped + vt) / c;
      ppeak = pplat + r * (vt / 1000) / ti;
    } else {
      dp = mode === "PRVC" ? vt * (1 - a * b) / ((1 - a) * (1 - b) * c) : pinsp;
      const end = c * dp * (1 - a) / (1 - a * b);
      trapped = end * b; volume = end - trapped;
      ppeak = peep + dp; pplat = peep + end / c;
    }
    const peepi = trapped / c, mv = volume * f / 1000;
    const vd = 2.2 * (pbwKg || 65) + vdExtra;
    const va = f * Math.max(volume - vd, 15) / 1000;
    return { vte: volume, ppeak, pplat, peepi, dp: pplat - peep - peepi, pinspUsed: dp, mv, te: t.te, ratio: t.ratio, tau, paco2: 0.863 * vco2 / va };
  }

  // Curvas em regime estável do mesmo pulmão: t (s), p (cmH₂O), flow (L/min), v (mL)
  function waves(s, cycles = 3, points = 360) {
    const L = lung(s);
    if (!L) return null;
    const { ti, c, r, peep, vt } = s, tau = L.tau, cycle = 60 / s.f, start = L.peepi * c;
    const out = { t: [], p: [], flow: [], v: [], duration: cycle * cycles, lung: L };
    for (let i = 0; i <= points; i++) {
      const t = i / points * cycle * cycles, x = i === points ? cycle : t % cycle;
      let p, flow, v;
      if (x < ti) {
        if (s.mode === "VCV") {
          v = start + vt * x / ti; flow = vt / 1000 / ti * 60; p = peep + v / c + r * flow / 60;
        } else {
          const end = c * L.pinspUsed;
          v = end + (start - end) * Math.exp(-x / tau); flow = (end - v) / tau * 60 / 1000; p = peep + L.pinspUsed;
        }
      } else {
        v = (start + L.vte) * Math.exp(-(x - ti) / tau); flow = -v / tau * 60 / 1000; p = peep;
      }
      out.t.push(t); out.p.push(p); out.flow.push(flow); out.v.push(v - start);
    }
    return out;
  }

  function alarms({ mv, vt, ppeak, peep }) {
    const lim = (v, r, step) => round(clamp(v, r.min, r.max), step);
    return {
      pawHigh: Math.max(lim((ok(ppeak) ? ppeak : 30) + 10, { min: 5, max: 50 }, 1), peep + 5),
      pawLow: lim(peep + 5, ALARM_RANGES.pawLow, 1),
      mvHigh: lim(mv * 1.5, ALARM_RANGES.mvHigh, 0.5),
      mvLow: lim(mv * 0.7, ALARM_RANGES.mvLow, 0.5),
      vteLow: lim(vt * 0.7, ALARM_RANGES.vteLow, 10),
      peepHigh: lim(peep + 5, ALARM_RANGES.peepHigh, 1),
      peepLow: peep >= 5 ? lim(peep - 3, ALARM_RANGES.peepLow, 1) : null,
      apnea: 20, fspontHigh: 35, volume: 80
    };
  }

  function plan({ sex = "M", height, scenario = "normal", mode = "VCV", o2, cstat, hco3 }) {
    const s = SCENARIOS[scenario] || SCENARIOS.normal, weight = pbw(sex, height);
    if (weight === null || height < 130 || height > 230) return null; // adulto apenas
    const fio2 = ok(o2) ? clamp(o2, 21, 100) : s.o2;
    const peep = s.peep === null ? peepFromFio2(fio2) : s.peep;
    const vt = Math.floor(s.mlkg * weight / 10) * 10; // arredonda para baixo: não ultrapassa o alvo
    const ti = mode === "VCV" ? s.tiV : s.ti;
    const t = timing(s.f, ti);
    const compliance = ok(cstat) && cstat > 0 ? cstat : null;
    const pinspRaw = compliance ? vt / compliance : 12;
    const pinsp = round(clamp(pinspRaw, 5, Math.min(70 - peep, 30 - peep > 5 ? 30 - peep : 5)), 1);
    const mv = vt * s.f / 1000;
    const paco2 = s.paco2 || (ok(hco3) ? [1.5 * hco3 + 6, 1.5 * hco3 + 10] : null);
    return { scenario, mode, pbw: weight, vt, vtRange: [round(4 * weight, 10), round(6 * weight, 10), round(8 * weight, 10)],
      mlkg: s.mlkg, f: s.f, ti, te: t.te, ratio: t.ratio, peep, o2: fio2, tslope: 0.1, flowTrig: 2, esens: s.esens,
      pinsp, pinspLimited: pinspRaw > pinsp + 0.5, pinspEstimated: !!compliance, psupp: 10, mv, flow: vt / 1000 / ti * 60,
      paco2, spo2: s.spo2, alarms: alarms({ mv, vt, peep, ppeak: mode === "VCV" ? 30 : peep + (mode === "PSV" ? 10 : pinsp) }) };
  }

  return { RANGES, ALARM_RANGES, PEEP_LOW, SCENARIOS, pbw, timing, peepFromFio2, mechanics, powerVCV, powerPCV,
    rateForPaco2, pinspForVt, rsbi, cylinder, lung, waves, alarms, plan, clamp, round, ok };
});
