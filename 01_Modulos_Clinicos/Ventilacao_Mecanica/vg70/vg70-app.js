/* VG70 360X — interface. Textos em vg70-content.js, contas em vg70-core.js. Dados clínicos não são enviados nem salvos; só o tema fica no aparelho. */
(() => {
  "use strict";
  const K = window.VG70Core, C = window.VG70Content;
  const EN = document.documentElement.lang.startsWith("en"), L = p => p[EN ? 1 : 0];
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const esc = v => String(v).replace(/[&<>"]/g, m => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[m]));
  const n = (v, d = 0) => K.ok(v) ? v.toLocaleString(EN ? "en-US" : "pt-BR", { minimumFractionDigits: d, maximumFractionDigits: d }) : "—";
  const val = id => { const t = $("#" + id).value.trim().replace(",", "."); return t === "" ? null : Number(t); };
  const li = items => items.map(i => `<li>${esc(L(i))}</li>`).join("");
  const field = (id, label, value, unit, extra = "") => `<label class="field" for="${id}"><span>${label}${unit ? ` <small>${unit}</small>` : ""}</span><input id="${id}" type="number" inputmode="decimal" value="${value}" ${extra}></label>`;
  const select = (id, label, opts) => `<label class="field" for="${id}"><span>${label}</span><select id="${id}">${opts.map(([v, t]) => `<option value="${v}">${esc(t)}</option>`).join("")}</select></label>`;
  const T = (pt, en) => EN ? en : pt;
  const checks = (group, items) => items.map((it, i) => `<label class="check"><input type="checkbox" data-group="${group}" id="${group}-${i}"><span>${esc(L(it))}</span></label>`).join("");

  /* ---------- Tema (mesma preferência do restante do site) ---------- */
  const PREF = "antigravity:a11y:v1", root = document.documentElement, clarity = $("#clarity-toggle");
  function paintTheme() {
    const light = root.classList.contains("a11y-light");
    clarity.setAttribute("aria-pressed", light);
    clarity.setAttribute("aria-label", light ? T("Voltar ao modo escuro", "Back to dark view") : T("Ativar visualização clara", "Turn on light view"));
    clarity.firstElementChild.textContent = light ? "🌙" : "☀️";
    $(".clarity-label", clarity).textContent = light ? T("Modo escuro", "Dark view") : T("Visualização clara", "Light view");
  }
  clarity.addEventListener("click", () => {
    const light = root.classList.toggle("a11y-light");
    root.classList.remove("a11y-contrast");
    paintTheme();
    if (!$("#painel").hidden) drawSim(); // redesenha as curvas com as novas cores
    try {
      const saved = JSON.parse(localStorage.getItem(PREF) || "{}") || {};
      localStorage.setItem(PREF, JSON.stringify({ ...saved, contrast: false, clarity: light, theme: light ? "light" : "dark" }));
    } catch (_) { /* sem armazenamento, o tema vale só nesta visita */ }
  });
  paintTheme();

  /* ---------- Abas ---------- */
  const tabs = $("#tabs"), panels = $("#panels");
  tabs.innerHTML = C.TABS.map(([id, icon, t], i) => `<button type="button" role="tab" id="tab-${id}" aria-controls="${id}" aria-selected="${!i}" tabindex="${i ? -1 : 0}"><span aria-hidden="true">${icon}</span> ${esc(L(t))}</button>`).join("");
  panels.innerHTML = C.TABS.map(([id, , t], i) => `<section role="tabpanel" id="${id}" aria-labelledby="tab-${id}" tabindex="-1" ${i ? "hidden" : ""}><h2>${esc(L(t))}</h2><div class="body"></div></section>`).join("");
  const body = id => $(`#${id} .body`);
  function open(id, focus) {
    if (!C.TABS.some(t => t[0] === id)) return;
    for (const [t] of C.TABS) {
      const on = t === id, b = $("#tab-" + t);
      b.setAttribute("aria-selected", on); b.tabIndex = on ? 0 : -1; $("#" + t).hidden = !on;
      if (on) { if (focus) b.focus(); tabs.scrollTo({ left: b.offsetLeft - 16 }); }
    }
    if (id === "painel") drawSim();
  }
  const go = (id, focus) => { open(id, focus); history.replaceState(null, "", "#" + id); };
  tabs.addEventListener("click", e => { const b = e.target.closest("[role=tab]"); if (b) go(b.id.slice(4)); });
  tabs.addEventListener("keydown", e => {
    const ids = C.TABS.map(t => t[0]), i = ids.indexOf(document.activeElement.id.slice(4));
    const next = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: ids.length - 1 }[e.key];
    if (next === undefined || i < 0) return;
    e.preventDefault(); go(ids[(next + ids.length) % ids.length], true);
  });
  document.addEventListener("click", e => {
    const b = e.target.closest("[data-go]"); if (!b) return;
    e.preventDefault(); go(b.dataset.go); $("#main").scrollIntoView();
  });
  window.addEventListener("hashchange", () => open(location.hash.slice(1)));

  /* ---------- Ficha ---------- */
  body("ficha").innerHTML = `
    <p class="lead">${T("Preencha e leve os números para o aparelho. Cada linha usa o nome da tecla do VG70.", "Fill in and take the numbers to the device. Each row uses the VG70 key name.")}</p>
    <form id="planForm" class="grid" autocomplete="off">
      ${select("pSex", T("Sexo", "Sex"), [["M", T("Masculino", "Male")], ["F", T("Feminino", "Female")]])}
      ${field("pHeight", T("Altura", "Height"), "", "cm", `min="130" max="230" placeholder="${T("ex.: 170", "e.g. 170")}"`)}
      ${select("pScen", T("Situação", "Situation"), Object.entries(C.SCENARIOS).map(([k, v]) => [k, L(v)]))}
      ${select("pMode", T("Modo", "Mode"), [["VCV", "VCV"], ["PCV", "PCV"], ["PRVC", "PRVC"], ["PSV", "SPONT/CPAP+PSV"]])}
      ${field("pO2", T("FiO₂ inicial", "Initial FiO₂"), "", "%", `min="21" max="100" placeholder="${T("opcional", "optional")}"`)}
      ${field("pC", T("Complacência, se medida", "Compliance, if measured"), "", "mL/cmH₂O", `min="5" max="150" placeholder="${T("opcional", "optional")}"`)}
      <div id="hcoBox" hidden>${field("pHco", T("Bicarbonato", "Bicarbonate"), "", "mEq/L", 'min="2" max="50"')}</div>
    </form>
    <div id="planOut" aria-live="polite"></div>
    <details class="card" open><summary>⚠️ ${T("8 padrões de fábrica que pegam o plantonista", "8 factory defaults that catch you out")}</summary>
      <div class="tablewrap"><table><thead><tr><th>${T("Padrão", "Default")}</th><th>${T("Risco", "Risk")}</th><th>${T("O que fazer", "What to do")}</th></tr></thead><tbody>
      ${C.DEFAULTS.map(r => `<tr>${r.map((c, i) => i ? `<td>${esc(L(c))}</td>` : `<th scope="row">${esc(L(c))}</th>`).join("")}</tr>`).join("")}</tbody></table></div></details>`;

  let planText = "";
  function renderPlan() {
    const scenario = $("#pScen").value, mode = $("#pMode").value, height = val("pHeight");
    $("#hcoBox").hidden = scenario !== "acidose";
    const out = $("#planOut");
    if (height === null) { planText = ""; out.innerHTML = `<p class="empty">📏 ${T("Digite a altura para gerar a ficha.", "Enter the height to build the sheet.")}</p>`; return; }
    const o2 = val("pO2"), cstat = val("pC"), hco3 = scenario === "acidose" ? val("pHco") : null;
    if (o2 !== null && (o2 < 21 || o2 > 100)) { planText = ""; out.innerHTML = `<p class="empty">${T("FiO₂ deve ficar entre 21 e 100%.", "FiO₂ must be between 21 and 100%.")}</p>`; return; }
    const p = K.plan({ sex: $("#pSex").value, height, scenario, mode, o2, cstat, hco3 });
    if (!p) { planText = ""; out.innerHTML = `<p class="empty">${T("Use altura de adulto, entre 130 e 230 cm. Esta ficha não serve para pediatria.", "Use an adult height, 130 to 230 cm. This sheet is not for pediatrics.")}</p>`; return; }
    const R = K.RANGES, rg = r => `${n(r.min, r.min % 1 ? 1 : 0)}–${n(r.max)}`, psv = mode === "PSV", rows = [];
    const add = (key, value, unit, range, why) => rows.push([key, value, unit, range, why]);
    if (mode === "VCV" || mode === "PRVC") add("Vt", n(p.vt), "mL", rg(R.vt), T(`${n(p.mlkg)} mL/kg × ${n(p.pbw, 1)} kg de peso predito`, `${n(p.mlkg)} mL/kg × ${n(p.pbw, 1)} kg predicted weight`));
    if (mode === "PCV") add("Pinsp", n(p.pinsp), "cmH₂O", "5–(70−PEEP)", p.pinspLimited ? T(`Limitada para o pico ficar em até 30. Aceite VT menor que ${n(p.vt)} mL ou revise a estratégia`, `Capped so the peak stays at 30 or below. Accept VT under ${n(p.vt)} mL or review strategy`) : p.pinspEstimated ? T(`VT ÷ complacência. Acima da PEEP. Ajuste até Vte ≈ ${n(p.vt)} mL`, `VT ÷ compliance. Above PEEP. Adjust until Vte ≈ ${n(p.vt)} mL`) : T(`Partida segura, acima da PEEP. Ajuste até Vte ≈ ${n(p.vt)} mL`, `Safe start, above PEEP. Adjust until Vte ≈ ${n(p.vt)} mL`));
    if (psv) add("Psupp", n(p.psupp), "cmH₂O", "0–(70−PEEP)", T(`Acima da PEEP. Ajuste para FR <30 e Vte perto de ${n(p.vt)} mL`, `Above PEEP. Adjust for rate <30 and Vte near ${n(p.vt)} mL`));
    if (!psv) { add("f", n(p.f), "rpm", rg(R.f), T(`Volume-minuto alvo ≈ ${n(p.mv, 1)} L/min`, `Target minute volume ≈ ${n(p.mv, 1)} L/min`));
      add("TInsp", n(p.ti, 2), "s", rg(R.ti), `I:E 1:${n(p.ratio, 1)} · ${T("expiração", "expiration")} ${n(p.te, 1)} s${mode === "VCV" ? ` · ${T("fluxo", "flow")} ≈ ${n(p.flow)} L/min` : ""}`); }
    add("PEEP", n(p.peep), "cmH₂O", rg(R.peep), scenario === "sdra" ? T("Tabela de PEEP baixa para esta FiO₂", "Low-PEEP table for this FiO₂") : scenario === "obstrutivo" ? T("Reavalie após medir auto-PEEP", "Reassess after measuring auto-PEEP") : T("Ponto de partida", "Starting point"));
    add("O₂", n(p.o2), "%", rg(R.o2), T(`Titule para SpO₂ ${p.spo2.join("–")}%`, `Titrate to SpO₂ ${p.spo2.join("–")}%`));
    if (mode !== "VCV") add("Tslope", n(p.tslope, 1), "s", rg(R.tslope), T("Subida da pressão. Mais curta se há fome de ar", "Pressure rise. Shorter with air hunger"));
    add(T("Trigger a fluxo", "Flow trigger"), n(p.flowTrig), "L/min", rg(R.flowTrig), T("Suba se houver autodisparo", "Raise if auto-triggering"));
    if (psv) add("Esens", n(p.esens), "%", rg(R.esens), p.esens > 25 ? T("Mais alta no obstrutivo: encurta a inspiração", "Higher in obstruction: shortens inspiration") : T("Padrão", "Default"));
    const A = p.alarms, D = K.ALARM_RANGES, off = "OFF", al = [
      [T("Paw alta", "High Paw"), n(A.pawHigh), "cmH₂O", n(D.pawHigh.def)], [T("Paw baixa", "Low Paw"), n(A.pawLow), "cmH₂O", n(D.pawLow.def)],
      [T("VM alta", "High MVe"), n(A.mvHigh, 1), "L/min", n(D.mvHigh.def)], [T("VM baixa", "Low MVe"), n(A.mvLow, 1), "L/min", n(D.mvLow.def)],
      [T("Vte baixo", "Low Vte"), n(A.vteLow), "mL", n(D.vteLow.def)], [T("PEEP alta", "High PEEP"), n(A.peepHigh), "cmH₂O", n(D.peepHigh.def)],
      [T("PEEP baixa", "Low PEEP"), A.peepLow === null ? off : n(A.peepLow), "cmH₂O", off], [T("Apneia", "Apnea"), n(A.apnea), "s", n(D.apnea.def)],
      [T("FR espontânea alta", "High fspont"), n(A.fspontHigh), "rpm", off], [T("Volume sonoro", "Alarm volume"), n(A.volume), "%", n(D.volume.def)]];
    const target = p.paco2 ? T(`Alvo inicial de PaCO₂: ${n(p.paco2[0])}–${n(p.paco2[1])} mmHg${scenario === "acidose" ? " (fórmula de Winter)" : ", com pH tolerável"}.`, `Initial PaCO₂ target: ${n(p.paco2[0])}–${n(p.paco2[1])} mmHg${scenario === "acidose" ? " (Winter formula)" : ", with a tolerable pH"}.`) : T("Informe o bicarbonato para calcular a PaCO₂ esperada.", "Enter bicarbonate to compute expected PaCO₂.");
    const modeName = psv ? "SPONT/CPAP+PSV" : mode;
    out.innerHTML = `<div class="cards3"><div class="stat"><small>${T("Peso predito", "Predicted weight")}</small><b>${n(p.pbw, 1)} kg</b></div><div class="stat"><small>VT 4 · 6 · 8 mL/kg</small><b>${p.vtRange.map(v => n(v)).join(" · ")}</b></div><div class="stat"><small>${T("Modo", "Mode")}</small><b>${modeName}</b></div></div>
      ${psv ? `<p class="warn">${T("PSV exige paciente com esforço próprio. Programe também o PCV de backup e a apneia.", "PSV requires a patient with their own effort. Also set the PCV backup and apnea.")}</p>` : ""}
      <h3>1. ${T("Teclas e valores", "Keys and values")}</h3>
      <div class="tablewrap"><table class="plan"><thead><tr><th>${T("Tecla", "Key")}</th><th>${T("Programe", "Set")}</th><th>${T("Por quê", "Why")}</th><th>${T("Faixa do VG70", "VG70 range")}</th></tr></thead><tbody>${rows.map(r => `<tr><th scope="row">${r[0]}</th><td class="big">${r[1]} <small>${r[2]}</small></td><td>${r[4]}</td><td>${r[3]}</td></tr>`).join("")}</tbody></table></div>
      <h3>2. ${T("Alarmes", "Alarms")}</h3>
      <div class="tablewrap"><table class="plan"><thead><tr><th>${T("Limite", "Limit")}</th><th>${T("Sugestão", "Suggestion")}</th><th>${T("Fábrica", "Factory")}</th></tr></thead><tbody>${al.map(r => `<tr><th scope="row">${r[0]}</th><td class="big">${r[1]} <small>${r[1] === off ? "" : r[2]}</small></td><td><span class="only-sm">${T("Fábrica", "Factory")}: </span>${r[3]}</td></tr>`).join("")}</tbody></table></div>
      <h3>3. ${T("No aparelho", "On the device")}</h3>
      <ol class="steps"><li>Main Menu → Ventilation Mode → <b>${modeName}</b></li><li>${T("Cada tecla: tocar (amarela) → girar → apertar", "Each key: touch (yellow) → turn → press")}</li><li><b>Accept</b></li><li>${T("Alarm Limits: ajustar antes de conectar", "Alarm Limits: set before connecting")}</li><li>Start Ventilation</li></ol>
      <p class="note">${target} ${esc(L(C.SCENARIO_TIPS[scenario]))}</p>
      <div class="actions"><button type="button" class="btn primary" id="copyPlan">📋 ${T("Copiar ficha", "Copy sheet")}</button><button type="button" class="btn" id="printPlan">🖨️ ${T("Imprimir", "Print")}</button><button type="button" class="btn" data-go="ajustes">🧮 ${T("Ajustar pela gasometria", "Adjust by blood gas")}</button></div><p id="copyMsg" role="status"></p>`;
    planText = [`VG70 · ${modeName} · ${L(C.SCENARIOS[scenario])}`, `${T("Peso predito", "Predicted weight")}: ${n(p.pbw, 1)} kg`, ...rows.map(r => `${r[0]}: ${r[1]} ${r[2]}`), `${T("ALARMES", "ALARMS")}`, ...al.map(r => `${r[0]}: ${r[1]}${r[1] === off ? "" : " " + r[2]}`), target, T("Ponto de partida educacional. Confira no aparelho e à beira do leito.", "Educational starting point. Verify on the device and at the bedside.")].join("\n");
  }
  $("#planForm").addEventListener("input", renderPlan); $("#planForm").addEventListener("submit", e => e.preventDefault());
  $("#planOut").addEventListener("click", async e => {
    if (e.target.closest("#printPlan")) window.print();
    if (e.target.closest("#copyPlan")) {
      let done = true; try { await navigator.clipboard.writeText(planText); } catch { done = false; }
      $("#copyMsg").textContent = done ? T("Ficha copiada.", "Sheet copied.") : T("Não consegui copiar. Use Imprimir.", "Could not copy. Use Print.");
    }
  });

  /* ---------- Painel de treino ---------- */
  const KEYS = { vt: "Vt", pinsp: "Pinsp", f: "f", ti: "TInsp", peep: "PEEP", o2: "O₂" };
  const ALK = { pawHigh: [["Paw alta", "High Paw"], 1, "cmH₂O"], pawLow: [["Paw baixa", "Low Paw"], 1, "cmH₂O"], mvLow: [["VM baixa", "Low MVe"], 0.5, "L/min"], vteLow: [["Vte baixo", "Low Vte"], 10, "mL"], peepHigh: [["PEEP alta", "High PEEP"], 1, "cmH₂O"], volume: [["Volume", "Volume"], 20, "%"] };
  let sim, sel = null, draft = null, menu = null, measured = {};
  body("painel").innerHTML = `
    <p class="lead">${T("Treine a sequência do VG70: tocar, girar, confirmar. É um simulador didático, com aparência própria.", "Practice the VG70 sequence: touch, turn, confirm. This is a teaching simulator with its own look.")}</p>
    ${select("mission", T("Missão", "Mission"), C.MISSIONS.map(m => [m.id, L(m.t)]))}
    <p id="story" class="note"></p>
    <div class="vent">
      <div class="ventbar"><span id="simMode"></span><button type="button" class="vkey" id="simMenu" aria-expanded="false">Main Menu</button><span id="simAlarm" role="status"></span></div>
      <div id="simMenuBox" hidden><p>Ventilation Mode</p><div class="row" id="simModes">${["VCV", "PCV", "PRVC"].map(m => `<button type="button" class="vkey" data-mode="${m}" aria-pressed="false">${m}</button>`).join("")}</div><div class="row"><button type="button" class="vkey ok" id="simAccept">Accept</button><button type="button" class="vkey" id="simClose">✕ ${T("Fechar", "Close")}</button></div></div>
      <canvas id="simCanvas" role="img" aria-label="${T("Curvas de pressão, fluxo e volume do paciente simulado", "Pressure, flow and volume waveforms of the simulated patient")}"></canvas>
      <div class="meas" id="simMeas"></div>
      <div class="keys" id="simKeys" aria-label="${T("Teclas de parâmetros", "Parameter keys")}" role="group"></div>
      <details class="vdet"><summary>Alarm Limits</summary><div class="keys" id="simAlKeys"></div></details>
      <div class="knob"><button type="button" class="vkey" id="kDown" aria-label="${T("Girar para menos", "Turn down")}">−</button><button type="button" class="vkey ok" id="kOk">${T("Apertar = confirmar", "Press = confirm")}</button><button type="button" class="vkey" id="kUp" aria-label="${T("Girar para mais", "Turn up")}">+</button></div>
      <p id="kMsg" role="status"></p>
      <div class="row"><button type="button" class="vkey" id="hInsp">Inspiratory Hold</button><button type="button" class="vkey" id="hExp">Expiratory Hold</button></div>
    </div>
    <div class="card"><h3>🎯 ${T("Metas da missão", "Mission goals")}</h3><ul id="goals" class="goals"></ul><p id="win" role="status"></p><details><summary>💡 ${T("Dica", "Hint")}</summary><p id="hint"></p></details><button type="button" class="btn" id="simReset">↺ ${T("Recomeçar", "Restart")}</button></div>`;
  function startMission() {
    const m = C.MISSIONS.find(x => x.id === $("#mission").value);
    sim = { m, w: K.pbw(m.sex, m.h), mode: m.mode, s: { ...m.s }, al: Object.fromEntries(Object.keys(ALK).map(k => [k, K.ALARM_RANGES[k].def])) };
    sel = draft = menu = null; measured = {}; $("#simMenuBox").hidden = true; $("#simMenu").setAttribute("aria-expanded", "false");
    $("#story").textContent = L(m.story); $("#hint").textContent = L(m.hint); $("#kMsg").textContent = T("Toque em uma tecla de parâmetro.", "Touch a parameter key.");
    drawSim();
  }
  const cfg = () => ({ mode: sim.mode, ...sim.s, c: sim.m.c, r: sim.m.r, vdExtra: sim.m.vd, pbwKg: sim.w });
  const isAl = k => k in ALK;
  const range = k => isAl(k) ? { ...K.ALARM_RANGES[k], step: ALK[k][1] } : k === "pinsp" ? { ...K.RANGES.pinsp, max: 70 - sim.s.peep } : K.RANGES[k];
  function drawSim() {
    if (!sim) return;
    const x = K.lung(cfg()), show = (k, v) => n(v, k === "ti" ? 2 : k === "mvLow" ? 1 : 0);
    const key = k => `<button type="button" class="vkey param${sel === k ? " sel" : ""}" data-k="${k}" aria-pressed="${sel === k}"><small>${isAl(k) ? L(ALK[k][0]) : KEYS[k]}</small><b>${show(k, sel === k ? draft : isAl(k) ? sim.al[k] : sim.s[k])}</b><small>${isAl(k) ? ALK[k][2] : K.RANGES[k].unit}</small></button>`;
    const focus = document.activeElement?.dataset?.k;
    $("#simMode").textContent = `${sim.mode} · ${T("Adulto", "Adult")} ${n(sim.w, 0)} kg`;
    $("#simKeys").innerHTML = [sim.mode === "PCV" ? "pinsp" : "vt", "f", "ti", "peep", "o2"].map(key).join("");
    $("#simAlKeys").innerHTML = Object.keys(ALK).map(key).join("");
    if (focus) $(`[data-k="${focus}"]`)?.focus();
    const on = [];
    if (x.ppeak > sim.al.pawHigh) on.push(T("Paw alta: VT cortado", "High Paw: VT cut short"));
    if (x.ppeak < sim.al.pawLow) on.push(T("Paw baixa", "Low Paw"));
    if (x.mv < sim.al.mvLow) on.push(T("VM baixa", "Low MVe"));
    if (x.vte < sim.al.vteLow) on.push(T("Vte baixo", "Low Vte"));
    if (sim.s.peep >= sim.al.peepHigh) on.push(T("PEEP alta", "High PEEP"));
    $("#simAlarm").textContent = on.length ? "🔔 " + on.join(" · ") : T("Sem alarmes", "No alarms"); $("#simAlarm").className = on.length ? "alarm" : "";
    $("#simMeas").innerHTML = [["Ppeak", n(x.ppeak), "cmH₂O"], ["Vte", n(x.vte), "mL"], ["MVe", n(x.mv, 1), "L/min"], ["I:E", `1:${n(x.ratio, 1)}`, ""], ["Pplat", n(measured.pplat), "cmH₂O"], [T("Auto-PEEP", "Auto-PEEP"), n(measured.peepi, 1), "cmH₂O"], ["PaCO₂ sim.", n(x.paco2), "mmHg"], ["VT/kg", n(x.vte / sim.w, 1), "mL/kg"]].map(m => `<div><small>${m[0]}</small><b>${m[1]}</b><small>${m[2]}</small></div>`).join("");
    const g = { vt6: x.vte <= 6.05 * sim.w, vt8: x.vte <= 8.05 * sim.w, pplat: K.ok(measured.pplat) && measured.pplat <= 30, dp: K.ok(measured.dp) && measured.dp <= 15, co2: x.paco2 >= 40 && x.paco2 <= 60, autopeep: K.ok(measured.peepi) && measured.peepi <= 3, modePCV: sim.mode === "PCV", vt390: x.vte >= 350 && x.vte <= 430, alPaw: sim.al.pawLow > sim.s.peep && sim.al.pawLow < x.ppeak, alMv: sim.al.mvLow >= 0.6 * x.mv && sim.al.mvLow < x.mv, alPeep: sim.al.peepHigh > sim.s.peep, alVol: sim.al.volume >= 60 };
    $("#goals").innerHTML = sim.m.goals.map(k => `<li class="${g[k] ? "done" : ""}">${g[k] ? "✅" : "⬜"} ${esc(L(C.GOALS[k]))}</li>`).join("");
    $("#win").textContent = sim.m.goals.every(k => g[k]) ? T("🏆 Missão cumprida!", "🏆 Mission accomplished!") : "";
    const w = K.waves(cfg()); if (w) paint($("#simCanvas"), w);
  }
  function paint(cv, w) {
    const W = cv.clientWidth; if (!W) return;
    const H = 270, d = window.devicePixelRatio || 1, g = cv.getContext("2d"), css = getComputedStyle(cv);
    cv.width = W * d; cv.height = H * d; g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, W, H);
    g.font = "12px system-ui"; g.lineWidth = 2;
    [["p", "Paw cmH₂O", "--w1"], ["flow", T("Fluxo L/min", "Flow L/min"), "--w2"], ["v", "Vol mL", "--w3"]].forEach(([k, label, color], i) => {
      const top = i * 90 + 20, h = 62, data = w[k], lo = Math.min(0, ...data), hi = Math.max(1, ...data), y = v => top + h - (v - lo) / (hi - lo) * h;
      g.strokeStyle = css.getPropertyValue("--grid"); g.lineWidth = 1; g.beginPath(); g.moveTo(0, y(0)); g.lineTo(W, y(0)); g.stroke();
      g.strokeStyle = g.fillStyle = css.getPropertyValue(color); g.lineWidth = 2; g.beginPath();
      data.forEach((v, j) => g[j ? "lineTo" : "moveTo"](w.t[j] / w.duration * W, y(v))); g.stroke();
      g.fillText(`${label} · max ${n({ p: w.lung.ppeak, v: w.lung.vte }[k] ?? Math.max(...data))}`, 4, top - 7);
    });
  }
  const vent = $(".vent");
  vent.addEventListener("click", e => {
    const b = e.target.closest("button"); if (!b) return;
    const msg = t => { $("#kMsg").textContent = t; };
    const confirmKey = () => {
      if (isAl(sel)) sim.al[sel] = draft; else { sim.s[sel] = draft; measured = {}; }
      const name = isAl(sel) ? L(ALK[sel][0]) : KEYS[sel]; sel = null; msg(T(`${name} confirmado.`, `${name} confirmed.`)); drawSim();
    };
    if (b.dataset.k) {
      if (sel === b.dataset.k) return confirmKey();
      sel = b.dataset.k; draft = isAl(sel) ? sim.al[sel] : sim.s[sel]; msg(T("Tecla amarela: gire (− / +) e aperte para confirmar.", "Yellow key: turn (− / +) and press to confirm.")); return drawSim();
    }
    if (b.id === "kUp" || b.id === "kDown") {
      if (!sel) return msg(T("Primeiro toque em uma tecla.", "Touch a key first."));
      const r = range(sel), v = K.clamp(K.round(draft + (b.id === "kUp" ? r.step : -r.step), r.step), r.min, r.max);
      const s = { ...sim.s, [sel]: v }, t = K.timing(s.f, s.ti);
      if (!t.inRange) return msg(T("Limite: f e TInsp dariam I:E fora de 1:10 a 4:1. Mude o outro parâmetro antes.", "Limit: f and TInsp would put I:E outside 1:10 to 4:1. Change the other parameter first."));
      if (sel === "pawHigh" && v < sim.s.peep + 5) return msg(T("Limite: Paw alta precisa ficar 5 acima da PEEP.", "Limit: high Paw must stay 5 above PEEP."));
      if ((sel === "pinsp" || sel === "peep") && sim.mode === "PCV" && s.pinsp + s.peep > sim.al.pawHigh) return msg(T("Limite: a pressão passaria do alarme de Paw alta.", "Limit: pressure would exceed the high Paw alarm."));
      draft = v; return drawSim();
    }
    if (b.id === "kOk") return sel ? confirmKey() : msg(T("Nada selecionado.", "Nothing selected."));
    if (b.id === "hInsp" || b.id === "hExp") {
      const x = K.lung(cfg());
      if (b.id === "hInsp") { measured.pplat = x.pplat; msg(T(`Pplat ${n(x.pplat)} cmH₂O. No aparelho, segure até estabilizar.`, `Pplat ${n(x.pplat)} cmH₂O. On the device, hold until stable.`)); }
      else { measured.peepi = x.peepi; msg(T(`PEEP total ${n(sim.s.peep + x.peepi, 1)}, auto-PEEP ${n(x.peepi, 1)} cmH₂O.`, `Total PEEP ${n(sim.s.peep + x.peepi, 1)}, auto-PEEP ${n(x.peepi, 1)} cmH₂O.`)); }
      if (K.ok(measured.pplat)) measured.dp = measured.pplat - sim.s.peep - (measured.peepi || 0);
      return drawSim();
    }
    const box = $("#simMenuBox"), mark = () => $$("#simModes button").forEach(x => x.setAttribute("aria-pressed", x.dataset.mode === menu));
    const toggle = v => { box.hidden = !v; $("#simMenu").setAttribute("aria-expanded", v); };
    if (b.id === "simMenu") { sel = null; menu = sim.mode; mark(); toggle(box.hidden); return drawSim(); }
    if (b.dataset.mode) { menu = b.dataset.mode; mark(); return msg(T(`${menu} escolhido. Falta tocar em Accept.`, `${menu} chosen. You still need to press Accept.`)); }
    if (b.id === "simClose") { const lost = menu !== sim.mode; toggle(false); return msg(lost ? T("Fechou sem Accept: nada mudou.", "Closed without Accept: nothing changed.") : ""); }
    if (b.id === "simAccept") {
      if (menu === "PCV" && sim.s.pinsp + sim.s.peep > sim.al.pawHigh) return msg(T("Pinsp + PEEP passa do alarme de Paw alta.", "Pinsp + PEEP exceeds the high Paw alarm."));
      sim.mode = menu; measured = {}; toggle(false); msg(T(`Modo ${menu} ativo. Confira o Vte.`, `${menu} mode active. Check Vte.`)); drawSim(); }
  });
  $("#mission").addEventListener("change", startMission); $("#simReset").addEventListener("click", startMission);
  new ResizeObserver(() => { if (!$("#painel").hidden) drawSim(); }).observe($("#panels"));

  /* ---------- Montagem, botões, modos ---------- */
  body("montagem").innerHTML = `<p class="lead">${T("Marque enquanto faz. As marcas somem ao fechar a página.", "Tick as you go. Ticks clear when the page closes.")}</p><p id="setupProg" class="note" role="status"></p>${C.SETUP.map((s, i) => `<fieldset class="card"><legend>${esc(L(s.t))}</legend>${checks("setup" + i, s.items)}</fieldset>`).join("")}<button type="button" class="btn" id="setupClear">↺ ${T("Limpar marcas", "Clear ticks")}</button>`;
  const progress = () => { const a = $$("#montagem input"); $("#setupProg").textContent = T(`${a.filter(x => x.checked).length} de ${a.length} itens conferidos`, `${a.filter(x => x.checked).length} of ${a.length} items checked`); };
  $("#montagem").addEventListener("change", progress); $("#setupClear").addEventListener("click", () => { $$("#montagem input").forEach(x => { x.checked = false; }); progress(); }); progress();
  body("botoes").innerHTML = `<p class="lead">${T("Regra de ouro: tocar, girar, apertar. Trocar de modo exige Accept.", "Golden rule: touch, turn, press. Changing mode requires Accept.")}</p>${C.HOWTO.map((h, i) => `<details class="card" ${i ? "" : "open"}><summary>${esc(L(h.t))}</summary><p class="path">${esc(L(h.path))}</p><ol class="steps">${li(h.steps)}</ol></details>`).join("")}`;
  body("modos").innerHTML = `<div class="cols">${C.MODES.map(m => `<article class="card"><h3>${esc(m.n)}</h3><p>${esc(L(m.d))}</p><p class="path">${esc(m.set)}</p><p><b>${T("Quando", "When")}:</b> ${esc(L(m.when))}</p><p><b>${T("Cuidado", "Watch")}:</b> ${esc(L(m.watch))}</p></article>`).join("")}</div>`;

  /* ---------- Ajustes ---------- */
  body("ajustes").innerHTML = `
    <div class="cols"><form class="card calc" data-calc="co2"><h3>${T("FR para a PaCO₂ alvo", "Rate for target PaCO₂")}</h3><div class="grid">${field("cF", T("FR total atual", "Current total rate"), "", "rpm")}${field("cCo", T("PaCO₂ atual", "Current PaCO₂"), "", "mmHg")}${field("cTg", T("PaCO₂ alvo", "Target PaCO₂"), "", "mmHg")}${field("cTi", "TInsp", "", "s", 'step="0.05"')}</div><output id="oCo2"></output></form>
    <form class="card calc" data-calc="pinsp"><h3>${T("Pinsp para o VT alvo (PCV)", "Pinsp for target VT (PCV)")}</h3><div class="grid">${field("cPi", T("Pinsp atual", "Current Pinsp"), "", "cmH₂O")}${field("cVt", T("Vte medido", "Measured Vte"), "", "mL")}${field("cVg", T("VT alvo", "Target VT"), "", "mL")}${field("cPe", "PEEP", "", "cmH₂O")}</div><output id="oPinsp"></output></form>
    <form class="card calc" data-calc="mec"><h3>${T("Mecânica depois da pausa", "Mechanics after the hold")}</h3><div class="grid">${field("mVt", "VT", "", "mL")}${field("mPk", T("Ppico", "Ppeak"), "", "cmH₂O")}${field("mPl", "Pplat", "", "cmH₂O")}${field("mPe", "PEEP", "", "cmH₂O")}${field("mAu", T("Auto-PEEP (vazio = não medida)", "Auto-PEEP (blank = not measured)"), "", "cmH₂O")}${field("mFl", T("Fluxo", "Flow"), "", "L/min")}${field("mF", T("FR", "Rate"), "", "rpm")}</div><output id="oMec"></output></form></div>
    <h3>${T("O que está errado?", "What is wrong?")}</h3>
    ${C.PROBLEMS.map(p => `<details class="card"><summary>${esc(L(p.t))}</summary><p class="path">${esc(L(p.key))}</p><ol class="steps">${li(p.do)}</ol></details>`).join("")}`;
  const need = T("Preencha os campos.", "Fill in the fields.");
  const calc = {
    co2() {
      const r = K.rateForPaco2({ f: val("cF"), paco2: val("cCo"), target: val("cTg") }); if (!r) return $("#oCo2").textContent = need;
      const ti = val("cTi"), t = K.ok(ti) ? K.timing(r.f, ti) : null;
      $("#oCo2").innerHTML = `<b>f = ${n(r.f)} rpm</b> (${T("conta", "math")}: ${n(r.raw, 1)}). ${r.capped ? T("Passou de 35: limitei. Reveja espaço morto, VT e alvo de pH.", "Above 35: capped. Review dead space, VT and pH target.") : ""} ${t ? (t.te <= 0 ? T("TInsp não cabe nesta FR.", "TInsp does not fit this rate.") : `I:E 1:${n(t.ratio, 1)}, ${T("expiração", "expiration")} ${n(t.te, 1)} s.`) : ""} ${T("Vale com VT, espaço morto e produção de CO₂ estáveis. Confira auto-PEEP e repita a gasometria.", "Assumes stable VT, dead space and CO₂ production. Check auto-PEEP and repeat the blood gas.")}`;
    },
    pinsp() {
      const v = K.pinspForVt({ pinsp: val("cPi"), vte: val("cVt"), target: val("cVg") }), peep = val("cPe"); if (v === null || v <= 0) return $("#oPinsp").textContent = need;
      $("#oPinsp").innerHTML = `<b>Pinsp ≈ ${n(v)} cmH₂O</b> ${T("acima da PEEP.", "above PEEP.")} ${K.ok(peep) ? `${T("Pico", "Peak")} ≈ ${n(v + peep)}. ${v + peep > 30 ? T("⚠️ Passa de 30: aceite VT menor.", "⚠️ Above 30: accept a lower VT.") : ""}` : ""} ${T("Estimativa linear. Suba de 2 em 2 e confira o Vte.", "Linear estimate. Move 2 at a time and check Vte.")}`;
    },
    mec() {
      const d = { vt: val("mVt"), ppeak: val("mPk"), pplat: val("mPl"), peep: val("mPe"), peepi: val("mAu"), flow: val("mFl") }, m = K.mechanics(d);
      if (m.dp === null) return $("#oMec").textContent = T("Preencha ao menos Pplat e PEEP, com Pplat maior que a PEEP total.", "Enter at least Pplat and PEEP, with Pplat above total PEEP.");
      const mp = K.powerVCV({ ...d, f: val("mF") });
      $("#oMec").innerHTML = `<b>ΔP ${n(m.dp)} cmH₂O</b> ${m.dp > 15 ? "⚠️" : "✅"} · Pplat ${n(d.pplat)} ${d.pplat > 30 ? "⚠️" : "✅"}<br>Cstat ${n(m.cstat)} mL/cmH₂O · Raw ${n(m.raw)} cmH₂O/L/s${K.ok(m.raw) && m.raw > 15 ? " ⚠️" : ""}${m.tau ? ` · ${T("expiração mínima (3 constantes)", "minimum expiration (3 time constants)")} ${n(3 * m.tau, 1)} s` : ""}${mp ? `<br>${T("Potência mecânica (VCV)", "Mechanical power (VCV)")} ${n(mp, 1)} J/min` : ""}${d.peepi === null ? `<br><small>${T("Sem auto-PEEP medida, a driving pressure pode estar superestimada.", "Without measured auto-PEEP, driving pressure may be overestimated.")}</small>` : ""}`;
    }
  };
  $$("form.calc").forEach(f => { f.addEventListener("input", () => calc[f.dataset.calc]()); f.addEventListener("submit", e => e.preventDefault()); calc[f.dataset.calc](); });

  /* ---------- Alarmes ---------- */
  const PR = { h: ["Alta", "High"], m: ["Média", "Medium"], l: ["Baixa", "Low"] };
  body("alarmes").innerHTML = `<div class="card danger"><h3>${T("Primeiros 30 segundos: olhe o paciente", "First 30 seconds: look at the patient")}</h3><ol class="steps"><li>${T("Dessaturou, ficou hipotenso ou você não entendeu? Desconecte, ventile com bolsa e O₂ a 100%, e chame ajuda.", "Desaturated, hypotensive or unclear? Disconnect, bag with 100% O₂ and call for help.")}</li><li>${T("Bolsa ventila fácil e ele melhora: o problema é o aparelho ou o circuito.", "Bagging is easy and the patient improves: the problem is the machine or circuit.")}</li><li>${T("Bolsa dura: tubo ou paciente. Use DOPE: Deslocamento, Obstrução, Pneumotórax, Equipamento.", "Bagging is hard: tube or patient. Use DOPE: Displacement, Obstruction, Pneumothorax, Equipment.")}</li></ol></div>
    <label class="field" for="alQ"><span>${T("Buscar alarme ou código", "Search alarm or code")}</span><input id="alQ" type="search" placeholder="${T("ex.: apneia, H9, vazamento", "e.g. apnea, H9, leak")}"></label><p id="alCount" role="status"></p><div id="alList" class="cols"></div>`;
  const fold = s => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  function renderAlarms() {
    const q = fold($("#alQ").value.trim()), hits = C.ALARMS.filter(a => !q || fold([a[1], L(a[2]), L(a[3]), L(a[4])].join(" ")).includes(q));
    $("#alCount").textContent = hits.length ? "" : T("Nenhum alarme encontrado. Veja o manual da sua versão.", "No alarm found. Check your version's manual.");
    $("#alList").innerHTML = hits.map(a => `<article class="card pr-${a[0]}"><h3>${esc(L(a[2]))} <small>${a[1]} · ${T("prioridade", "priority")} ${L(PR[a[0]]).toLowerCase()}</small></h3><p>${esc(L(a[3]))}</p><p><b>${T("Faça", "Do")}:</b> ${esc(L(a[4]))}</p></article>`).join("");
  }
  $("#alQ").addEventListener("input", renderAlarms); renderAlarms();

  /* ---------- Logística ---------- */
  body("logistica").innerHTML = `<form class="card" id="cyl"><h3>${T("Quanto dura o cilindro?", "How long will the cylinder last?")}</h3><div class="grid">${field("yL", T("Volume de água do cilindro", "Cylinder water volume"), "", "L")}${field("yB", T("Pressão no manômetro", "Gauge pressure"), "", "bar")}${field("yM", T("Volume-minuto", "Minute volume"), "", "L/min", 'step="0.1"')}${field("yO", "FiO₂", "", "%")}</div><output id="oCyl"></output></form>
    <fieldset class="card"><legend>${T("Transporte", "Transport")}</legend>${checks("transp", C.TRANSPORT)}</fieldset>
    <div class="card"><h3>${T("Rotina do aparelho", "Device routine")}</h3><div class="tablewrap"><table><tbody>${C.ROUTINE.map(r => `<tr><th scope="row">${esc(L(r[0]))}</th><td>${esc(L(r[1]))}</td></tr>`).join("")}</tbody></table></div></div>`;
  function renderCyl() {
    const o2 = val("yO"), r = K.cylinder({ liters: val("yL"), bar: val("yB"), mv: val("yM"), o2 }), out = $("#oCyl");
    if (!r || o2 < 21 || o2 > 100) return out.textContent = T("Preencha os quatro campos. O volume de água vem gravado no cilindro.", "Fill in all four fields. Water volume is stamped on the cylinder.");
    const h = m => m === Infinity ? "∞" : m >= 60 ? `${n(Math.floor(m / 60))} h ${n(Math.floor(m % 60))} min` : `${n(Math.floor(m))} min`;
    out.innerHTML = `<b>${T("Planeje até", "Plan up to")} ${h(r.safeMinutes)}</b> (${T("metade da autonomia teórica de", "half the theoretical")} ${h(r.minutes)}).<br><small>${n(r.gas)} L ${T("úteis, já descontados 30 bar de reserva. Consumo estimado", "usable, after a 30 bar reserve. Estimated use")} ${n(r.use, 1)} L/min, ${T("com 3 L/min de fluxo de base presumido. Vazamento e FiO₂ 100% na aspiração gastam mais.", "with an assumed 3 L/min bias flow. Leaks and 100% FiO₂ during suction use more.")}</small>`;
  }
  $("#cyl").addEventListener("input", renderCyl); $("#cyl").addEventListener("submit", e => e.preventDefault()); renderCyl();

  /* ---------- TEMI ---------- */
  body("temi").innerHTML = `<p id="score" class="note" role="status"></p>${C.QUIZ.map((q, i) => `<fieldset class="card quiz" data-q="${i}"><legend>${i + 1}. ${esc(L(q.q))}</legend><div class="opts">${q.o.map((o, j) => `<button type="button" class="btn" data-o="${j}">${"ABCD"[j]}) ${esc(L(o))}</button>`).join("")}</div><p class="why" role="status"></p></fieldset>`).join("")}<h3>Flashcards</h3><div class="cols">${C.CARDS.map(c => `<details class="card"><summary>${esc(L(c[0]))}</summary><p>${esc(L(c[1]))}</p></details>`).join("")}</div>`;
  const hitsQ = {}, score = () => { const a = Object.values(hitsQ); $("#score").textContent = T(`${a.filter(Boolean).length} acertos em ${a.length} respondidas (total ${C.QUIZ.length})`, `${a.filter(Boolean).length} correct of ${a.length} answered (total ${C.QUIZ.length})`); };
  $("#temi").addEventListener("click", e => {
    const b = e.target.closest("[data-o]"); if (!b) return;
    const box = b.closest(".quiz"), i = +box.dataset.q, q = C.QUIZ[i]; if (i in hitsQ) return;
    hitsQ[i] = +b.dataset.o === q.a;
    $$("[data-o]", box).forEach((x, j) => { x.setAttribute("aria-disabled", "true"); if (j === q.a) x.classList.add("right"); else if (x === b) x.classList.add("wrong"); });
    $(".why", box).textContent = `${hitsQ[i] ? T("✅ Certo.", "✅ Correct.") : T(`❌ A resposta é ${"ABCD"[q.a]}.`, `❌ The answer is ${"ABCD"[q.a]}.`)} ${L(q.w)}`; score();
  }); score();

  /* ---------- Fontes ---------- */
  body("fontes").innerHTML = `<ul class="steps">${li(C.LIMITS)}</ul><h3>${T("Fontes", "Sources")}</h3><ol class="steps">${C.SOURCES.map(([t, u]) => `<li><a href="${u}" target="_blank" rel="noopener noreferrer">${esc(t)}</a></li>`).join("")}</ol><p class="note">${T("Fontes consultadas em 28/12/2026. Revise antes de usar em protocolo local.", "Sources accessed on 2026-12-28. Review before using in a local protocol.")}</p>`;

  renderPlan(); startMission(); if (location.hash) open(location.hash.slice(1));
})();
