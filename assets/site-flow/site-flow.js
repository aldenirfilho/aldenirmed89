/* AldenirMed 360X · continuidade entre páginas (28/12/2026)
   1. Links com #: várias páginas montam o conteúdo por JavaScript, então o
      navegador procura o destino antes de ele existir e para no topo. Aqui a
      chegada é refeita quando o destino aparece e enquanto a página se ajusta.
   2. No celular, os botões flutuantes saem da frente enquanto a leitura desce.
   Sem dependências, sem armazenamento e sem rede. */
(() => {
  'use strict';
  const root = document.documentElement;

  /* ── 1. Chegada nos links com # ── */
  const settleOnHash = () => {
    let id = '';
    try { id = decodeURIComponent(location.hash.slice(1)); } catch (_) { return; }
    if (!id) return;
    const stopAt = Date.now() + 5000;
    const gestures = ['wheel', 'touchstart', 'pointerdown', 'keydown'];
    let timer = 0;
    let lastTop = null;
    const stop = () => {
      clearInterval(timer);
      gestures.forEach((name) => removeEventListener(name, stop, true));
    };
    /* Quem já começou a rolar ou tocar na página manda. */
    gestures.forEach((name) => addEventListener(name, stop, { capture: true, passive: true }));
    timer = setInterval(() => {
      if (Date.now() > stopAt) { stop(); return; }
      const target = document.getElementById(id);
      if (!target) return;
      /* Destino dentro de um bloco recolhido: abre o caminho até ele. */
      for (let box = target.closest('details:not([open])'); box; box = box.parentElement.closest('details:not([open])')) box.open = true;
      if (!target.getClientRects().length) return;
      const top = Math.round(target.getBoundingClientRect().top + scrollY);
      if (top === lastTop) return;
      lastTop = top;
      target.scrollIntoView({ block: 'start', behavior: 'instant' });
    }, 200);
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', settleOnHash);
  else settleOnHash();

  /* ── 2. Direção da leitura ── */
  let previous = scrollY;
  addEventListener('scroll', () => {
    const current = Math.max(0, scrollY);
    if (Math.abs(current - previous) < 12) return;
    root.classList.toggle('sf-reading', current > previous && current > 120);
    previous = current;
  }, { passive: true });
})();
