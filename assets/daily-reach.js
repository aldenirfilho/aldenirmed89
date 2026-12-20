/* Um sinal comum para todos os navegadores, com deduplicação local por dia UTC.
   Não registra identidade, e-mail, página, referência ou termos da busca. */
(() => {
  'use strict';
  const loader = document.querySelector('script[data-antigravity-analytics]');
  const key = 'aldenirmed360x:ultimo-dia-utc';
  const event = 'am360x-navegador-dia-v1';
  if (!loader || loader.dataset.enabled !== 'true' || loader.dataset.dailyEvent !== event ||
      loader.dataset.siteCode !== 'aldenirrochadeoliveirafilho1989' ||
      location.origin !== 'https://aldenirfilho.github.io' ||
      !location.pathname.startsWith('/aldenirmed89/') || window.top !== window ||
      navigator.webdriver || navigator.globalPrivacyControl || navigator.doNotTrack === '1') return;
  async function once() {
    const today = new Date().toISOString().slice(0,10);
    if (document.visibilityState !== 'visible' || localStorage.getItem('skipgc') === 't' ||
        localStorage.getItem(key) === today) return;
    // Reservar antes de enviar evita concorrência com outras abas. Se o
    // armazenamento estiver bloqueado, nenhum evento é enviado.
    localStorage.setItem(key,today);
    const url = new URL('https://aldenirrochadeoliveirafilho1989.goatcounter.com/count');
    url.search = new URLSearchParams({p:event,e:'1',ns:'1',t:'Alcance diário 360X'});
    try {
      const result = await fetch(url,{credentials:'omit',cache:'no-store',keepalive:true,
        referrerPolicy:'no-referrer',redirect:'error'});
      if (!result.ok && localStorage.getItem(key) === today) localStorage.removeItem(key);
    } catch (_) {
      // O destino pode ter recebido o sinal antes de uma interrupção.
      // Reter a data evita outra tentativa e a duplicação dos registros.
    }
  }
  async function measure() {
    if (document.visibilityState !== 'visible') return;
    try {
      if (navigator.locks?.request) await navigator.locks.request(key,once);
      else await once();
    } catch (_) { /* Navegação continua sem medição. */ }
  }
  document.addEventListener('visibilitychange',measure);
  window.addEventListener('pageshow',measure);
  measure();
})();
