/* Public counts only. No tracking script, identifiers, credentials or user-supplied URLs. */
(() => {
  'use strict';
  const core = window.CrewDailyMetrics;
  const site = 'aldenirrochadeoliveirafilho1989';
  const host = 'aldenirfilho.github.io';
  const byId = id => document.getElementById(id);
  const fmt = n => n === null ? '—' : n.toLocaleString('pt-BR');
  const shortDate = day => day.slice(5).split('-').reverse().join('/');
  const cache = new Map();
  const refresh = byId('refreshCounter');
  const rankGroup = byId('rankGroup'), rankPeriod = byId('rankPeriod'), more = byId('rankMore');
  let sections = [], ranking = [], rankJob = 0, limited = false, failures = 0;
  let day;

  async function json(url) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 7000);
    try {
      const res = await fetch(url, {signal:controller.signal, credentials:'omit', referrerPolicy:'no-referrer', redirect:'error'});
      if (!res.ok) {
        const empty = res.status === 404 && core.parseCount(await res.json().catch(()=>null)) === 0;
        throw Object.assign(Error(), {status:res.status, noRows:empty});
      }
      return await res.json();
    } finally { clearTimeout(timer); }
  }

  async function read(path, start, end, fallback) {
    const query = start ? '?start=' + start + (end ? '&end=' + end : '') : '';
    const key = encodeURIComponent(path) + '.json' + query;
    const cached = cache.get(key);
    if (cached && Date.now() - cached.at < 15 * 60 * 1000) return cached.value;
    if (limited) return null;
    try {
      const value = core.parseCount(await json('https://' + site + '.goatcounter.com/counter/' + key));
      failures = 0;
      if (value !== null) cache.set(key, {value, at:Date.now()});
      return value;
    } catch (error) {
      if (path === event && error.status === 404 && error.noRows) return 0;
      if (error.status === 403 || error.status === 429 || (error.status !== 404 && ++failures >= 4)) limited = true;
      // Some routes are recorded only as /index.html. Never sum both aliases.
      if (error.status === 404 && fallback && fallback !== path) return read(fallback, start, end);
      return null;
    }
  }

  // O GoatCounter inclui eventos no TOTAL. Deduzir só o evento diário
  // do mesmo intervalo. Uma ausência explícita do evento não é falha de rede.
  const event = 'am360x-navegador-dia-v1';
  async function visits(_, start, end) {
    const [all, markers] = await Promise.all([read('TOTAL',start,end),read(event,start,end)]);
    return all !== null && markers !== null && all >= markers ? all - markers : null;
  }

  function bars(id, rows) {
    const max = Math.max(1, ...rows.map(r => r.count ?? 0));
    const list = byId(id);
    list.replaceChildren();
    for (const {label, count, path} of rows) {
      const row = document.createElement('li');
      const title = document.createElement(path ? 'a' : 'span');
      if (path) {
        title.href = 'https://' + host + path;
        title.target = '_blank';
        title.rel = 'noreferrer';
      }
      title.textContent = label;
      const value = document.createElement('strong');
      value.textContent = fmt(count);
      if (count === null) value.setAttribute('aria-label', 'Sem dados');
      row.append(title, value);
      if (count !== null) {
        const bar = document.createElement('meter');
        bar.max = max;
        bar.value = count;
        bar.setAttribute('aria-hidden', 'true');
        row.append(bar);
      }
      list.append(row);
    }
  }

  function showRank(expanded) {
    more.hidden = ranking.length <= 6;
    more.setAttribute('aria-expanded', String(expanded));
    more.textContent = expanded ? 'Mostrar menos' : 'Mostrar todas (' + ranking.length + ')';
    bars('rankRows', expanded ? ranking : ranking.slice(0, 6));
  }

  async function rank() {
    const job = ++rankJob;
    const blog = rankGroup.value === 'blog';
    const days = Number(rankPeriod.value);
    const start = days ? core.utcDate(day, 1 - days) : undefined;
    const status = byId('rankStatus');
    status.textContent = 'Consultando o ranking…';
    ranking = [];
    showRank(false);
    byId('missingRoutes').hidden = true;
    const missing = byId('missingRows');
    missing.replaceChildren();
    let routes = sections;
    if (blog) {
      try {
        const data = await json('../blog-plantao/data/posts.json');
        routes = core.routeList(data.posts.map(p => ({path:p.url,label:p.title})));
      } catch {
        if (job === rankJob) status.textContent = 'Não foi possível obter o catálogo de posts.';
        return;
      }
    }
    if (job !== rankJob) return;
    const results = [];
    let cursor = 0;
    async function worker() {
      while (job === rankJob && cursor < routes.length) {
        const route = routes[cursor++];
        const count = await read(route.canonical, start, undefined, route.path);
        if (job !== rankJob) return;
        results.push({...route, count});
      }
    }
    await Promise.all([worker(), worker(), worker()]);
    if (job !== rankJob) return;
    ranking = results.filter(r => r.count !== null).sort((a,b) => b.count - a.count || a.label.localeCompare(b.label,'pt-BR'));
    const period = start ? shortDate(start) + ' a ' + shortDate(day) + ' UTC' : 'Acumulado';
    status.textContent = ranking.length
      ? period + ' · Dados de ' + ranking.length + ' de ' + routes.length + (blog ? ' posts.' : ' páginas de entrada.')
      : 'Nenhuma contagem disponível para este recorte.';
    if (limited) status.textContent += ' Consulta interrompida. Tente mais tarde.';
    for (const route of results.filter(r => r.count === null)) {
      const row = document.createElement('li');
      row.textContent = route.label;
      missing.append(row);
    }
    byId('missingRoutes').hidden = ranking.length === routes.length;
    showRank(false);
  }

  async function trend(today, total) {
    const rows = [];
    for (let offset = -6; offset < 0; ++offset) {
      const date = core.utcDate(day, offset);
      rows.push({label:shortDate(date), count:await core.dayVisits(date, visits)});
    }
    rows.push({label:'Hoje · parcial',count:today});
    bars('trendRows', rows);
    const partial = rows.some(row => row.count === null);
    const mismatch = total !== null && rows.reduce((n,r) => n + r.count, 0) !== total;
    byId('trendStatus').textContent = partial
      ? 'Série parcial. O traço indica que a contagem não pôde ser confirmada.'
      : mismatch ? 'A fonte ainda está atualizando os totais. A soma dos dias difere do período.' : '';
  }

  async function load() {
    refresh.disabled = rankGroup.disabled = rankPeriod.disabled = true;
    const status = byId('counterStatus');
    status.textContent = 'Consultando o GoatCounter…';
    day = core.utcDate(Date.now());
    const start = core.utcDate(day, -6);
    byId('todayLabel').textContent = shortDate(day) + ' · parcial';
    byId('weekLabel').textContent = shortDate(start) + ' a ' + shortDate(day);
    byId('trendRows').replaceChildren();
    byId('trendStatus').textContent = 'Consultando os dias…';
    byId('rankStatus').textContent = 'Consultando as páginas…';
    byId('missingRoutes').hidden = true;
    ranking = [];
    showRank(false);
    for (const id of ['visitsToday','visitsWeek','visitsTotal']) byId(id).textContent = '—';
    try {
      const config = await json('../data/site-analytics.json');
      if (!(config.enabled === true && config.visitorCounterEnabled === true && config.siteCode === site &&
            config.publicHost === host && config.publicPathPrefix === '/aldenirmed89/')) throw Error();
      sections = core.routeList(config.routes).slice(0,30);
      const [today, week, total] = await Promise.all([visits('TOTAL',day), visits('TOTAL',start), visits('TOTAL')]);
      byId('visitsToday').textContent = fmt(today);
      byId('visitsWeek').textContent = fmt(week);
      byId('visitsTotal').textContent = fmt(total);
      const partial = [today,week,total].includes(null);
      status.textContent = 'GoatCounter · Consulta às ' + new Date().toLocaleTimeString('pt-BR',{timeZone:'UTC'}) +
        ' UTC · Atualização em até 4 h.' + (partial ? ' Contagens indisponíveis aparecem como —.' : '');
      await Promise.all([rank(),trend(today,week)]);
    } catch {
      status.textContent = 'Contador público indisponível. Confira a conexão ou abra um relatório local.';
      byId('trendStatus').textContent = byId('rankStatus').textContent = 'Sem dados.';
      sections = [];
    } finally {
      refresh.disabled = false;
      rankGroup.disabled = rankPeriod.disabled = !sections.length;
    }
  }

  refresh.addEventListener('click', () => {
    ++rankJob;
    cache.clear();
    limited = false;
    failures = 0;
    load();
  });
  more.addEventListener('click', () => showRank(more.getAttribute('aria-expanded') !== 'true'));
  rankGroup.addEventListener('change',rank);
  rankPeriod.addEventListener('change',rank);
  load();
})();
