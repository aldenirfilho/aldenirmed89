/* AldenirMed 360X · guia da página (28/12/2026)
   Marca no guia a seção que está na tela e recolhe o cabeçalho enquanto a
   leitura desce; ele volta ao subir. Sem JavaScript, o guia é uma lista de
   links comum e o cabeçalho fica como estava. */
(() => {
  'use strict';
  const root = document.documentElement;
  const guide = document.getElementById('pageGuide');
  const header = document.querySelector('body > header');
  if (!guide || !header) return;
  const list = guide.querySelector('.page-guide-list');
  const stops = [...guide.querySelectorAll('a[href^="#"]')]
    .map((link) => ({ link, section: document.getElementById(link.getAttribute('href').slice(1)) }))
    .filter((stop) => stop.section);

  let current = null;
  const mark = (stop) => {
    if (stop === current) return;
    current?.link.removeAttribute('aria-current');
    current = stop;
    if (!stop) return;
    stop.link.setAttribute('aria-current', 'true');
    const box = stop.link.parentElement;
    list.scrollTo({ left: box.offsetLeft - (list.clientWidth - box.offsetWidth) / 2 });
  };

  /* O cabeçalho só recolhe quando ninguém está usando os menus dele. */
  const headerBusy = () => header.contains(document.activeElement)
    || header.querySelector('details[open],.menu-open,[aria-expanded="true"]');

  let previous = scrollY;
  let queued = false;
  const update = () => {
    queued = false;
    const y = Math.max(0, scrollY);
    if (Math.abs(y - previous) >= 12) {
      root.classList.toggle('header-away', y > previous && y > 400 && !headerBusy());
      previous = y;
    } else if (y <= 400) root.classList.remove('header-away');
    const line = guide.getBoundingClientRect().bottom + innerHeight * .4;
    let found = null;
    for (const stop of stops) {
      const box = stop.section.getBoundingClientRect();
      if (box.top <= line && box.bottom > line) found = stop;
    }
    if (found || stops[0].section.getBoundingClientRect().top > line) mark(found);
  };
  const queue = () => { if (!queued) { queued = true; requestAnimationFrame(update); } };
  addEventListener('scroll', queue, { passive: true });
  addEventListener('resize', queue);
  header.addEventListener('focusin', () => root.classList.remove('header-away'));
  update();

  /* No celular o mapa é mais largo que a tela: começa pelo centro, onde estão
     os temas, e não pela borda vazia. */
  const map = document.querySelector('.map-scroll');
  if (map) map.scrollLeft = (map.scrollWidth - map.clientWidth) / 2;
})();
