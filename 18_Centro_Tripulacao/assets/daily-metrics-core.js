/* Só agregados podem sair do conversor local. O contrato JSON rejeita campos individuais. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.CrewDailyMetrics = factory();
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';
  const dayPattern = /^\d{4}-\d{2}-\d{2}$/;
  const number = (v) => Number.isSafeInteger(v) && v >= 0;
  const validDay = (v) => {
    if (typeof v !== 'string' || !dayPattern.test(v)) return false;
    const date = new Date(v + 'T12:00:00Z');
    return Number.isFinite(date.getTime()) && date.toISOString().slice(0,10) === v;
  };
  function keys(obj, allowed) {
    if (!obj || typeof obj !== 'object' || Array.isArray(obj) || Object.keys(obj).some(k => !allowed.includes(k))) throw Error('Formato não reconhecido: use somente o relatório agregado do conversor.');
  }
  function validate(data) {
    keys(data, ['schemaVersion','status','source','days']);
    if (data.schemaVersion !== 1 || !['ready','unavailable'].includes(data.status) || !Array.isArray(data.days) || data.days.length > 3660) throw Error('Versão ou série diária inválida.');
    keys(data.source, ['provider','generatedAt','timezone','method','sourceSha256','excludedRows','coverage']);
    const src=data.source;
    if (typeof src.provider !== 'string' || src.provider.length > 80 || !['America/Fortaleza','UTC'].includes(src.timezone) || typeof src.method !== 'string' || src.method.length > 700) throw Error('Origem ou fuso horário inválido.');
    if (src.generatedAt !== null && (typeof src.generatedAt !== 'string' || !Number.isFinite(Date.parse(src.generatedAt)))) throw Error('Data da exportação inválida.');
    if (src.sourceSha256 !== null && !/^[a-f0-9]{64}$/.test(src.sourceSha256)) throw Error('Hash da origem inválido.');
    if (typeof src.coverage !== 'string' || src.coverage.length > 300 || !number(src.excludedRows)) throw Error('Cobertura inválida.');
    const seen = new Set();
    const days=data.days.map(day => {
      keys(day,['date','visitors','views','pages']);
      if (!validDay(day.date) || seen.has(day.date) || !number(day.views) || (day.visitors !== null && (!number(day.visitors) || day.visitors > day.views)) || !Array.isArray(day.pages) || day.pages.length > 10000) throw Error('Dia repetido, data ou contagem inválida.');
      seen.add(day.date); const paths=new Set();
      const pages=day.pages.map(page=> {
        keys(page,['path','views']);
        if (typeof page.path !== 'string' || !/^\/aldenirmed89\/[A-Za-z0-9_./%~-]*$/.test(page.path) || /(?:\.\.|%2e|%2f|%5c)/i.test(page.path) || paths.has(page.path) || !number(page.views)) throw Error('Página inválida ou repetida.');
        paths.add(page.path); return {path:page.path, views:page.views};
      });
      if (pages.reduce((sum,p)=>sum+p.views,0) !== day.views) throw Error('Visualizações do dia não conferem com as páginas.');
      return {date:day.date, visitors:day.visitors, views:day.views, pages};
    }).sort((a,b)=>a.date.localeCompare(b.date));
    if (!number(days.reduce((sum,day)=>sum+day.views,0))) throw Error('Totais excedem a precisão segura do relatório.');
    if (data.status === 'unavailable' && days.length) throw Error('Fonte indisponível não pode conter observações.');
    return {schemaVersion:1,status:data.status,source:{...src},days};
  }
  function select(data,start,end) {
    const days=data.days.filter(d=>(!start || d.date>=start) && (!end || d.date<=end));
    const pageMap=new Map();
    days.forEach(d=>d.pages.forEach(p=>pageMap.set(p.path,(pageMap.get(p.path)||0)+p.views)));
    return {days,views:days.length ? days.reduce((n,d)=>n+d.views,0) : null,
      visitorDays:days.length && days.every(d=>d.visitors !== null) ? days.reduce((n,d)=>n+d.visitors,0) : null,
      pages:Array.from(pageMap,([path,views])=>({path,views})).sort((a,b)=>b.views-a.views||a.path.localeCompare(b.path))};
  }
  const prefix = '/aldenirmed89/';
  function parseCount(record) {
    // count_unique is a legacy alias for count. It does not count distinct people.
    if (typeof record?.count === 'number') return number(record.count) ? record.count : null;
    if (typeof record?.count !== 'string') return null;
    const display = record.count.trim();
    if (!/^(?:\d+|\d{1,3}([., \u00a0\u202f])\d{3}(?:\1\d{3})*)$/.test(display)) return null;
    const n = Number(display.replace(/\D/g, ''));
    return number(n) ? n : null;
  }

  function utcDate(now, offset = 0) {
    const day = new Date(now);
    day.setUTCDate(day.getUTCDate() + offset);
    return day.toISOString().slice(0, 10);
  }

  // /counter/ accepts date-only values at 00:00 UTC, inclusive of both hourly
  // buckets. For a closed day remove hour 00 of the next day from the result.
  async function dayVisits(date, read) {
    const end = utcDate(date, 1);
    const span = await read('TOTAL', date, end);
    if (!number(span)) return null;
    const boundary = await read('TOTAL', end, end);
    return number(boundary) && span >= boundary ? span - boundary : null;
  }

  function routeList(rows) {
    const seen = new Set();
    return rows.flatMap(({path, label}) => {
      if (typeof label !== 'string' || !label.trim() || typeof path !== 'string' ||
          !/^(?:[A-Za-z0-9_-]+\/)*[A-Za-z0-9_-]+\.html$/.test(path) || seen.has(path)) return [];
      seen.add(path);
      return [{path:prefix + path, canonical:prefix + path.replace(/(^|\/)index\.html$/, '$1'), label}];
    });
  }

  // CSV v2 from GoatCounter uses Go encoding/csv: quotes may contain commas,
  // doubled quotes and line breaks. Yield one row at a time and never log input.
  function* csvRows(text) {
    const input = text.replace(/^\uFEFF/, '').replace(/\r\n/g, '\n');
    let row = [], field = '', quoted = false, closed = false;
    for (let i = 0; i <= input.length; i++) {
      const c = input[i] ?? '\n';
      if (quoted) {
        if (c !== '"') field += c;
        else if (input[i + 1] === '"') { field += '"'; ++i; }
        else { quoted = false; closed = true; }
      } else if (c === ',' || c === '\n') {
        if (c === '\n' && !row.length && !field && !closed) continue;
        row.push(field);
        if (row.length > 100) throw Error('CSV com excesso de colunas.');
        if (c === '\n') { yield row; row = []; }
        field = ''; closed = false;
      } else if (closed || (field && c === '"')) throw Error('Aspas inválidas no CSV.');
      else if (c === '"') quoted = true;
      else field += c;
    }
    if (quoted) throw Error('Campo incompleto no CSV.');
  }

  function aggregateCSV(text, routes) {
    const rows = csvRows(text);
    const header = rows.next().value || [];
    const [event, bot, session, date] = ['Event','Bot','Session','Date'].map(k => header.indexOf(k));
    if (header[0] !== '2Path' || new Set(header).size !== header.length ||
        header.includes('Path') || [event,bot,session,date].includes(-1)) {
      throw Error('Use a exportação CSV v2 original do GoatCounter.');
    }
    const allowed = new Map();
    for (const {canonical,path} of routeList(routes)) {
      allowed.set(path,canonical);
      allowed.set(canonical,canonical);
      if (canonical.endsWith('/')) allowed.set(canonical.slice(0,-1),canonical);
    }
    const zone = 'America/Fortaleza';
    const calendar = new Intl.DateTimeFormat('sv-SE',{timeZone:zone,year:'numeric',month:'2-digit',day:'2-digit'});
    const days = new Map();
    let excludedRows = 0;
    for (const row of rows) {
      if (row.length !== header.length || !['false','true'].includes(row[event]) || !/^\d+$/.test(row[bot]))
        throw Error('Linha inválida no CSV v2.');
      const path = allowed.get(row[0].split(/[?#]/,1)[0]);
      if (!path || row[event] === 'true' || Number(row[bot]) !== 0) { excludedRows++; continue; }
      const stamp = row[date];
      const time = new Date(stamp);
      if (!validDay(stamp.slice(0,10)) || !/T(?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$/.test(stamp) || !Number.isFinite(time.getTime()))
        throw Error('Data inválida ou sem fuso no CSV.');
      const key = calendar.format(time);
      if (!days.has(key)) days.set(key,{views:0, pages:new Map(), sessions:new Set()});
      const day = days.get(key);
      day.views++;
      day.pages.set(path,(day.pages.get(path)||0)+1);
      const id = row[session].trim();
      if (id && /[^0-]/.test(id)) day.sessions?.add(id);
      else day.sessions = null;
    }
    if (!days.size) throw Error('Nenhum acesso às páginas reconhecidas no CSV. Confira o período e o site da exportação.');
    const report = {schemaVersion:1,status:'ready',source:{
      provider:'GoatCounter · CSV v2', timezone:zone, generatedAt:new Date().toISOString(), sourceSha256:null,
      method:'Sessões distintas em cada dia, entre as páginas reconhecidas. Um identificador ausente ou inválido impede a estimativa do dia. Visualizações incluem recargas.',
      excludedRows,coverage:'Somente páginas do catálogo do site, do monitor e do blog. Registros excluídos por evento, robô ou rota fora do catálogo — ' + excludedRows + '.'
    },days:Array.from(days,([date,day])=>({date,views:day.views,visitors:day.sessions?.size ?? null,
      pages:Array.from(day.pages,([path,views])=>({path,views})).sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0)}))};
    return validate(report);
  }

  return {validate,select,validDay,parseCount,utcDate,dayVisits,routeList,aggregateCSV};
});
