/* Ficha compacta do VG70 para embutir no RespiraCrit e no RespiraSense. Contas em vg70-core.js. */
(() => {
  "use strict";
  const EN = document.documentElement.lang.startsWith("en"), T = (pt, en) => EN ? en : pt;
  const n = (v, d = 0) => v.toLocaleString(EN ? "en-US" : "pt-BR", { minimumFractionDigits: d, maximumFractionDigits: d });
  const SCEN = [["normal", T("Pulmão sem doença importante", "No major lung disease")], ["sdra", T("SDRA / pulmão rígido", "ARDS / stiff lung")], ["obstrutivo", T("DPOC ou asma", "COPD or asthma")], ["neuro", T("Neurocrítico", "Neurocritical")], ["acidose", T("Acidose metabólica grave", "Severe metabolic acidosis")]];
  /* patient(): {sex:"M"|"F", height, o2 (%), cstat, hco3}; guide: endereço do guia completo */
  function mount(root, { patient, guide }) {
    const K = window.VG70Core;
    if (!K) { root.textContent = T("Ficha do VG70 indisponível sem conexão. Abra o guia completo quando estiver online.", "VG70 sheet unavailable offline. Open the full guide when you are online."); return () => {}; }
    root.innerHTML = `<div class="vgm-form"><label>${T("Situação", "Situation")}<select data-s>${SCEN.map(([v, t]) => `<option value="${v}">${t}</option>`).join("")}</select></label><label>${T("Modo", "Mode")}<select data-m><option>VCV</option><option>PCV</option><option>PRVC</option></select></label></div><div data-out aria-live="polite"></div><p><a href="${guide}">${T("Abrir o guia completo do VG70: treino no painel, montagem, alarmes e transporte →", "Open the full VG70 guide: panel practice, setup, alarms and transport →")}</a></p>`;
    const out = root.querySelector("[data-out]"), scen = root.querySelector("[data-s]"), mode = root.querySelector("[data-m]");
    function render() {
      const x = patient(), p = K.plan({ ...x, scenario: scen.value, mode: mode.value });
      if (!p) { out.innerHTML = T("<p>Informe a altura do adulto, entre 130 e 230 cm.</p>", "<p>Enter the adult height, between 130 and 230 cm.</p>"); return; }
      const A = p.alarms, set = [mode.value === "PCV" ? ["Pinsp", `${n(p.pinsp)} cmH₂O ${T("acima da PEEP", "above PEEP")}`] : ["Vt", `${n(p.vt)} mL`], ["f", `${n(p.f)} rpm`], ["TInsp", `${n(p.ti, 2)} s (I:E 1:${n(p.ratio, 1)})`], ["PEEP", `${n(p.peep)} cmH₂O`], ["O₂", `${n(p.o2)}%`]];
      const al = [[T("Paw alta / baixa", "Paw high / low"), `${n(A.pawHigh)} / ${n(A.pawLow)} cmH₂O`, "40 / 5"], [T("VM alta / baixa", "MV high / low"), `${n(A.mvHigh, 1)} / ${n(A.mvLow, 1)} L/min`, "30 / 1"], [T("Vte baixo", "Vte low"), `${n(A.vteLow)} mL`, "250"], [T("PEEP alta", "PEEP high"), `${n(A.peepHigh)} cmH₂O`, "10"], [T("Volume sonoro", "Alarm volume"), `${A.volume}%`, "20%"]];
      out.innerHTML = `<p>${T("Ponto de partida para", "Starting point for")} <b>${n(p.pbw, 1)} kg ${T("de peso predito", "predicted body weight")}</b>. ${T("SpO₂ alvo", "Target SpO₂")} ${p.spo2.join("–")}%${p.paco2 ? ` · ${T("PaCO₂ alvo", "target PaCO₂")} ${p.paco2.map(v => n(v)).join("–")} mmHg` : ""}.</p>
        <table><thead><tr><th>${T("Tecla do VG70", "VG70 key")}</th><th>${T("Programe", "Set")}</th></tr></thead><tbody>${set.map(r => `<tr><th scope="row">${r[0]}</th><td>${r[1]}</td></tr>`).join("")}</tbody></table>
        <table><thead><tr><th>${T("Alarme", "Alarm")}</th><th>${T("Sugestão", "Suggested")}</th><th>${T("Fábrica", "Factory")}</th></tr></thead><tbody>${al.map(r => `<tr><th scope="row">${r[0]}</th><td>${r[1]}</td><td>${r[2]}</td></tr>`).join("")}</tbody></table>
        <ol><li>Main Menu → Ventilation Mode → <b>${mode.value}</b>.</li><li>${T("Em cada tecla: tocar (fica amarela), girar o botão, apertar para confirmar.", "On each key: touch it (it turns yellow), turn the knob, press to confirm.")}</li><li>${T("Tocar em <b>Accept</b>. Sem Accept, nada muda.", "Touch <b>Accept</b>. Without Accept, nothing changes.")}</li><li>${T("Ajustar Alarm Limits antes de conectar. Depois, Start Ventilation.", "Set Alarm Limits before connecting. Then Start Ventilation.")}</li><li>${T("Inspiratory Hold para Pplat e Expiratory Hold para auto-PEEP, com paciente passivo.", "Inspiratory Hold for Pplat and Expiratory Hold for auto-PEEP, with a passive patient.")}</li></ol>
        <p><small>${T("Confira a altura no cadastro do aparelho: o padrão de fábrica é 150 cm. Material educacional; valide no aparelho e à beira do leito.", "Check the height in the patient entry: the factory default is 150 cm. Educational material; validate on the device and at the bedside.")}</small></p>`;
    }
    root.addEventListener("input", render); render();
    return render;
  }
  window.VG70Mini = { mount };
})();
