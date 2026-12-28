"use strict";
(() => {
  const byId = (id) => document.getElementById(id);
  const fold = (text) => text.normalize("NFD").replace(/[\u0300-\u036f]/g, "")
    .toLocaleLowerCase("pt-BR").replace(/[-_./]+/g, " ");
  const form = byId("panelFilters"), search = byId("panelSearch");
  const kind = byId("panelKind"), root = byId("panelRoot");
  const entries = [...document.querySelectorAll(".entry[data-kind]")];
  const roots = [...document.querySelectorAll("[data-root-group]")];
  const datasets = [...document.querySelectorAll("[data-section]")];
  const jump = document.querySelector(".jump");
  // Indexar os campos separados, sem repetir os atalhos do mapa e do diretório na busca.
  const index = entries.map(entry => {
    const fields = [...entry.querySelectorAll("h3, .eyebrow, p, .entry-links a")];
    return fold([entry.id.replace(/^destino-/, ""), entry.dataset.terms, ...fields.map(el => el.textContent)].join(" "));
  });

  function render() {
    const terms = fold(search.value).split(/\s+/).filter(Boolean);
    root.disabled = kind.value === "sites" || kind.value === "repositories";
    let count = 0;
    entries.forEach((entry, i) => {
      const show = (kind.value === "all" || entry.dataset.kind === kind.value) &&
        (root.disabled || root.value === "all" || entry.dataset.root === root.value) &&
        terms.every(term => index[i].includes(term));
      entry.hidden = !show;
      if (show) count += 1;
    });
    for (const group of [...roots, ...datasets]) {
      const matches = group.querySelectorAll(".entry:not([hidden])").length;
      group.hidden = !matches;
      group.querySelector("[data-count]").textContent = matches;
      if (group.dataset.section) {
        const link = jump.querySelector('a[href="#' + group.id + '"]');
        link.hidden = !matches;
        link.querySelector("span").textContent = matches;
      } else {
        group.querySelector("[data-unit]").textContent = matches === 1 ? "iniciativa" : "iniciativas";
      }
    }
    jump.hidden = !count;
    byId("panelStatus").textContent = count ? `${count} de ${entries.length} registros exibidos.` : "Nenhum resultado.";
    byId("panelEmpty").hidden = count !== 0;
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const first = entries.find(entry => !entry.hidden);
    if (!first) { search.focus(); return; }
    first.tabIndex = -1;
    first.focus({ preventScroll: true });
    first.scrollIntoView({ block: "start" });
  });
  search.addEventListener("input", render);
  kind.addEventListener("change", render);
  root.addEventListener("change", render);
  byId("panelClear").addEventListener("click", () => {
    search.value = ""; kind.value = "all"; root.value = "all"; render(); search.focus();
  });
  // Os saltos preservam os filtros e a volta à busca permite continuar a digitar.
  document.querySelectorAll('a[href="#explorar"]').forEach(link => {
    link.addEventListener("click", event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      search.focus({ preventScroll: true });
      form.scrollIntoView({ block: "start" });
    });
  });
  window.addEventListener("pageshow", render);
  render();
  form.hidden = false;
})();
