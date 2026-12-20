(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const {utcDate,validDay} = window.CrewDailyMetrics;
  const calendar = $('reportDay'), button = $('reportLatest'), more = $('autoMore');
  const earliest = '2026-12-19';
  const base = 'https://raw.githubusercontent.com/aldenirfilho/aldenirmed89/audiencia-diaria/';
  const fmt = n => n === null ? '—' : n.toLocaleString('pt-BR');
  const human = day => day.split('-').reverse().join('/');
  const yesterday = () => utcDate(Date.now(),-1);
  const valid = n => Number.isSafeInteger(n) && n >= 0;
  let controller, rows = [];
  async function json(path, signal) {
    const response = await fetch(path,{signal,credentials:'omit',referrerPolicy:'no-referrer',cache:'no-store',redirect:'error'});
    if (response.status === 404) return null;
    if (!response.ok) throw Error();
    return response.json();
  }

  function validate(data, date, config) {
    if (data?.schemaVersion !== 1 || data.date !== date || !valid(data.visits) ||
        !Number.isFinite(Date.parse(data.generatedAt)) || !Array.isArray(data.sections) ||
        !(data.visitors === null || (valid(data.visitors) && date >= '2026-12-21')) ||
        !valid(data.coverage?.observed) || !valid(data.coverage.monitored) ||
        data.coverage.observed > data.coverage.monitored || data.sections.length > data.coverage.observed) throw Error();
    const labels = new Map([...config.routes,...(config.dailyRoutes || [])].map(r=>[r.path,r.label]));
    let sum = 0;
    for (const row of data.sections) {
      if (!/^(?:[A-Za-z0-9_-]+\/)*[A-Za-z0-9_-]+\.html$/.test(row.path) ||
          !labels.has(row.path) || labels.get(row.path) !== row.label || !valid(row.visits)) throw Error();
      labels.delete(row.path);
      sum += row.visits;
    }
    if (sum > data.visits) throw Error();
    return data;
  }

  function draw(expanded) {
    const list = $('autoRanking');
    list.replaceChildren();
    more.hidden = rows.length <= 5;
    more.textContent = expanded ? 'Mostrar menos' : 'Ver todas as seções (' + rows.length + ')';
    more.setAttribute('aria-expanded',String(expanded));
    const maximum = Math.max(1,...rows.map(r=>r.visits));
    for (const r of rows.slice(0,expanded ? rows.length : 5)) {
      const li = document.createElement('li'), link = document.createElement('a');
      const meter = document.createElement('meter'), value = document.createElement('strong');
      link.href = '../' + r.path;
      link.textContent = r.label;
      value.textContent = fmt(r.visits);
      meter.max = maximum;
      meter.value = r.visits;
      meter.setAttribute('aria-hidden','true');
      li.append(link,value,meter);
      list.append(li);
    }
  }
  async function load(day, recent = false) {
    controller?.abort();
    controller = new AbortController();
    const current = controller;
    calendar.max = yesterday();
    $('autoTitle').textContent = 'Fechamento diário';
    const status = $('autoStatus');
    rows = []; draw(false);
    for (const id of ['autoVisits','autoVisitors','autoCoverage']) $(id).textContent = '—';
    $('visitorExplanation').textContent = 'Navegadores distintos no dia';
    if (!validDay(day) || day < earliest || day > calendar.max) {
      status.textContent = 'Escolha uma data desde 19/12/2026 até ontem em UTC.';
      return;
    }
    calendar.value = day;
    status.textContent = 'Buscando o relatório de ' + human(day) + '…';
    const timer = setTimeout(()=>current.abort(),13000);
    try {
      const [config, report] = await Promise.all([json('../data/site-analytics.json',current.signal),
        json(base + day + '.json', current.signal)]);
      let data = report, selected = day;
      if (recent && !report && day > earliest) {
        selected = utcDate(day,-1);
        data = await json(base + selected + '.json',current.signal);
      }
      if (controller !== current) return;
      if (!data) {
        status.textContent = 'O fechamento ainda não está disponível para ' + human(day) + '. Consulte o histórico abaixo ou escolha outro dia.';
        return;
      }
      validate(data,selected,config);
      calendar.value = selected;
      $('autoTitle').textContent = (selected === yesterday() ? 'Ontem · ' : 'Dia · ') + human(selected);
      $('autoVisits').textContent = fmt(data.visits);
      $('autoVisitors').textContent = fmt(data.visitors);
      $('autoCoverage').textContent = data.coverage.observed + ' de ' + data.coverage.monitored;
      $('visitorExplanation').textContent = selected < '2026-12-21' ? 'Primeiro dia completo em 21/12/2026.' :
        data.visitors === null ? 'Sem sinal diário confirmado.' : 'Uma vez por navegador no dia.';
      rows = data.sections.slice().sort((a,b)=>b.visits - a.visits || a.label.localeCompare(b.label,'pt-BR'));
      draw(false);
      status.textContent = (selected !== day ? 'O fechamento de ontem está pendente. Exibindo a véspera. ' : '') +
        'GoatCounter · Gerado em ' + new Date(data.generatedAt).toLocaleString('pt-BR',{timeZone:'America/Fortaleza'}) +
        ' em Fortaleza.' + (!rows.length ? ' Nenhuma seção com contagem confirmada.' : '');
    } catch (_) {
      if (controller === current) status.textContent = 'Não foi possível conferir o fechamento. Tente novamente ou consulte as visitas abaixo.';
    } finally { clearTimeout(timer); }
  }
  button.addEventListener('click',()=>load(yesterday()));
  calendar.addEventListener('change',()=>load(calendar.value));
  more.addEventListener('click',()=>draw(more.getAttribute('aria-expanded')!=='true'));
  load(yesterday(),true);
  const privacy = $('privacyChoice');
  function displayPreference(change=false) {
    try {
      if (change) {
        if (localStorage.getItem('skipgc') === 't') localStorage.removeItem('skipgc');
        else localStorage.setItem('skipgc','t');
      }
      const paused = localStorage.getItem('skipgc') === 't';
      privacy.textContent = paused ? 'Reativar contagem' : 'Desativar contagem neste navegador';
      $('privacyState').textContent = navigator.globalPrivacyControl || navigator.doNotTrack === '1'
        ? 'O navegador já solicita privacidade. A medição ficará desativada.'
        : (paused ? 'Desativada' : 'Permitida') + ' neste navegador. A escolha vale para páginas abertas a partir de agora neste domínio.';
    } catch (_) {
      privacy.disabled = true;
      $('privacyState').textContent = 'O armazenamento está bloqueado. O site dispensa a medição.';
    }
  }
  displayPreference();
  privacy.addEventListener('click',()=>displayPreference(true));
  function anchor() {
    for (const id of ['privacidade','importar']) if (location.hash === '#'+id) $(id).open=true;
  }
  window.addEventListener('hashchange',anchor);
  anchor();
})();
