/* Ficha compacta do VG70 para embutir no RespiraCrit e no RespiraSense. Contas em vg70-core.js. */
(() => {
  "use strict";
  const n = (v, d = 0) => v.toLocaleString("pt-BR", { minimumFractionDigits: d, maximumFractionDigits: d });
  const SCEN = [["normal", "Pulmão sem doença importante"], ["sdra", "SDRA / pulmão rígido"], ["obstrutivo", "DPOC ou asma"], ["neuro", "Neurocrítico"], ["acidose", "Acidose metabólica grave"]];
  /* patient(): {sex:"M"|"F", height, o2 (%), cstat, hco3}; guide: endereço do guia completo */
  function mount(root, { patient, guide }) {
    const K = window.VG70Core;
    if (!K) { root.textContent = "Ficha do VG70 indisponível sem conexão. Abra o guia completo quando estiver online."; return () => {}; }
    root.innerHTML = `<div class="vgm-form"><label>Situação<select data-s>${SCEN.map(([v, t]) => `<option value="${v}">${t}</option>`).join("")}</select></label><label>Modo<select data-m><option>VCV</option><option>PCV</option><option>PRVC</option></select></label></div><div data-out aria-live="polite"></div><p><a href="${guide}">Abrir o guia completo do VG70: treino no painel, montagem, alarmes e transporte →</a></p>`;
    const out = root.querySelector("[data-out]"), scen = root.querySelector("[data-s]"), mode = root.querySelector("[data-m]");
    function render() {
      const x = patient(), p = K.plan({ ...x, scenario: scen.value, mode: mode.value });
      if (!p) { out.innerHTML = "<p>Informe a altura do adulto, entre 130 e 230 cm.</p>"; return; }
      const A = p.alarms, set = [mode.value === "PCV" ? ["Pinsp", `${n(p.pinsp)} cmH₂O acima da PEEP`] : ["Vt", `${n(p.vt)} mL`], ["f", `${n(p.f)} rpm`], ["TInsp", `${n(p.ti, 2)} s (I:E 1:${n(p.ratio, 1)})`], ["PEEP", `${n(p.peep)} cmH₂O`], ["O₂", `${n(p.o2)}%`]];
      const al = [["Paw alta / baixa", `${n(A.pawHigh)} / ${n(A.pawLow)} cmH₂O`, "40 / 5"], ["VM alta / baixa", `${n(A.mvHigh, 1)} / ${n(A.mvLow, 1)} L/min`, "30 / 1"], ["Vte baixo", `${n(A.vteLow)} mL`, "250"], ["PEEP alta", `${n(A.peepHigh)} cmH₂O`, "10"], ["Volume sonoro", `${A.volume}%`, "20%"]];
      out.innerHTML = `<p>Ponto de partida para <b>${n(p.pbw, 1)} kg de peso predito</b>. SpO₂ alvo ${p.spo2.join("–")}%${p.paco2 ? ` · PaCO₂ alvo ${p.paco2.map(v => n(v)).join("–")} mmHg` : ""}.</p>
        <table><thead><tr><th>Tecla do VG70</th><th>Programe</th></tr></thead><tbody>${set.map(r => `<tr><th scope="row">${r[0]}</th><td>${r[1]}</td></tr>`).join("")}</tbody></table>
        <table><thead><tr><th>Alarme</th><th>Sugestão</th><th>Fábrica</th></tr></thead><tbody>${al.map(r => `<tr><th scope="row">${r[0]}</th><td>${r[1]}</td><td>${r[2]}</td></tr>`).join("")}</tbody></table>
        <ol><li>Main Menu → Ventilation Mode → <b>${mode.value}</b>.</li><li>Em cada tecla: tocar (fica amarela), girar o botão, apertar para confirmar.</li><li>Tocar em <b>Accept</b>. Sem Accept, nada muda.</li><li>Ajustar Alarm Limits antes de conectar. Depois, Start Ventilation.</li><li>Inspiratory Hold para Pplat e Expiratory Hold para auto-PEEP, com paciente passivo.</li></ol>
        <p><small>Confira a altura no cadastro do aparelho: o padrão de fábrica é 150 cm. Material educacional; valide no aparelho e à beira do leito.</small></p>`;
    }
    root.addEventListener("input", render); render();
    return render;
  }
  window.VG70Mini = { mount };
})();
