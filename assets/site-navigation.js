(() => {
  'use strict';
  const input = document.getElementById('quickSearch');
  const list = document.getElementById('quickResults');
  const status = document.getElementById('quickSearchStatus');
  if (!input || !list || !status) return;

  const en = document.documentElement.lang.startsWith('en');
  const t = (pt, english) => en ? english : pt;
  const routes = new Map();
  const fold = value => String(value || '').normalize('NFKD').replace(/[\u0300-\u036f]/g, '')
    .toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
  const tags = item => Array.isArray(item.tags) ? item.tags.filter(tag => typeof tag === 'string').join(' ') : '';
  const titles = new Map([
    ['18_Centro_Tripulacao/painel-visitas.html', t('Visitas por dia e seções mais acessadas', 'Daily visitors and top sections')],
    ['blog-plantao/index.html', t('Blog de Plantão UTI', 'ICU Shift Blog')],
    ['ecossistema/index.html#sites-publicos', t('Universo 360X · sites e projetos', '360X universe · sites and projects')]
  ]);
  const aliases = new Map([
    ['18_Centro_Tripulacao/index.html#associacao', 'sócio associar associação gratuita cadastro assinatura alertas avisos notificações email e-mail receber novidades atualizações postagens seguir newsletter boletim feed atom subscribe membership notifications'],
    ['18_Centro_Tripulacao/painel-visitas.html', 'monitor painel visitas visitantes audiência acessos visualizações estatísticas métricas analytics views tráfego ranking páginas'],
    ['ecossistema/index.html#sites-publicos', 'ecossistema complexo rede diretório universo 360x'],
    ['blog-plantao/index.html', 'blog artigos posts atualização plantão uti'],
    ['blog-plantao/perda-visual-bilateral-hiv-sifilis-tronco/index.html', 'visão perda da visão'],
    ['blog-plantao/nutricao-parenteral-na-uti/index.html', 'npt np'],
    ['blog-plantao/extubacao-segura/index.html', 'retirada tubo desmame ventilatório'],
    ['blog-plantao/morte-encefalica-protocolo-cfm/index.html', 'morte cerebral me'],
    ['blog-plantao/decanulacao-traqueostomia/index.html', 'retirada cânula tqt'],
    ['01_Modulos_Clinicos/AVC_Turbo_TEMI/index.html', 'derrame acidente vascular cerebral ictus stroke'],
    ['01_Modulos_Clinicos/Sindrome_Coronariana_Aguda/index.html', 'sca iam infarto enfarte stemi nstemi'],
    ['01_Modulos_Clinicos/Almanaque_ECG/index.html', 'eletrocardiograma ekg'],
    ['01_Modulos_Clinicos/Sepse_Choque_Septico/index.html', 'sepsis septicemia'],
    ['01_Modulos_Clinicos/RCP_Turbo_TEMI/index.html', 'reanimação ressuscitação parada cardiorrespiratória pcr acls'],
    ['09_POCUS_Hub/index.html', 'ultrassom ultrassonografia ecografia usg ultrasound'],
    ['14_SAPS3_Calculator/index.html', 'saps3 gravidade prognóstico'],
    ['13_RenalDose_Antimicrobianos/index.html', 'antibióticos dose posologia ajuste renal hemodiálise'],
    ['01_Modulos_Clinicos/Ventilacao_Mecanica/respirasense/index.html', 'ventilador ventilação mecânica vm sdra'],
    ['01_Modulos_Clinicos/Ventilacao_Mecanica/vg70/index.html', 'vg70 vg-70 aeonmed ventilador respirador aparelho manual alarmes painel ajuste vm']
  ]);

  // Merge the short name in the menu and the richer descriptions on the cards.
  function add(href, title, kind, keywords = '', priority = 0) {
    if (typeof title !== 'string' || !title.trim()) return;
    const previous = routes.get(href);
    const current = previous && previous.priority > priority ? previous : {title:titles.get(href) || title, kind, priority};
    routes.set(href, {
      href, title:current.title, kind:current.kind, priority:current.priority,
      name:fold(current.title),
      terms:fold([previous?.terms, title, keywords, kind, aliases.get(href)].join(' '))
    });
  }

  const moduleKind = t('Módulo', 'Module');
  const ecosystem = t('Universo 360X', '360X universe');
  const blogKind = t('Blog de Plantão', 'ICU Shift Blog');
  const libraryKind = t('Biblioteca IA · conferir revisão na fonte', 'AI Library · check review status');
  const calculator = t('Calculadora', 'Calculator');
  const lessonKind = t('Videoaula · apostila e slides', 'Video lesson · notes and slides');
  const feed = document.getElementById('blog-plantao');
  const selector = 'a.module-card, a[data-search-route], #siteNavMenu a, .topic-pill, .quick-door, a.neuro-resource-card, a.uti360x-primary, a[href^="ecossistema/"], .bp360-list a';
  document.querySelectorAll(selector).forEach(card => {
    const href = card.getAttribute('href')?.trim();
    if (!href || card.hasAttribute('download')) return;
    const remote = /^https:\/\/(?:aldenirfilho\.github\.io|[a-z0-9-]+\.aldenirmed\.chatgpt\.site)(?:\/|$)/i.test(href);
    if (!remote && !/^(?:[\w-]+\/)*[\w.-]*(?:#[\w-]+)?$/.test(href)) return;
    if (href.startsWith('#') && !document.getElementById(href.slice(1))) return;
    const post = card.closest('.bp360-list');
    const heading = card.querySelector('h3,strong,b')?.textContent.trim();
    const primary = card.dataset.searchTitle;
    const title = (en && heading ? heading : primary || heading || card.textContent.trim()).replace(/^[^\p{L}\d]+/u, '');
    const kind = post ? blogKind : remote || href.startsWith('ecossistema/') ? ecosystem :
      (!en && card.dataset.searchKind) || (card.matches('.module-card') ? moduleKind : t('Atalho', 'Shortcut'));
    add(href, title, kind, [card.textContent, card.dataset.searchTerms, primary].join(' '),
      titles.has(href) ? 5 : primary ? 4 : card.matches('.module-card') ? 3 : heading ? 2 : 1);
  });

  // These IDs open the corresponding calculator directly, including its <details>.
  const tools = [
    ['dva', 'Drogas vasoativas', 'Vasoactive drugs', 'vasopressor noradrenalina nora adrenalina dobuta dobutamina milrinona vasopressina bomba vazão infusão diluição'],
    ['sed', 'Sedoanalgesia contínua', 'Continuous sedation', 'sedação analgesia propofol midazolam fentanil dexmedetomidina cetamina'],
    ['bnm', 'Bloqueador neuromuscular', 'Neuromuscular blocker', 'bloqueio cisatracúrio rocurônio vecurônio'],
    ['insulina', 'Insulina EV', 'IV insulin', 'glicemia cetoacidose cad'],
    ['hemo', 'PAM e índice de choque', 'MAP and shock index', 'pressão arterial média'],
    ['pbw', 'Peso predito e volume corrente', 'Predicted body weight and tidal volume', 'ventilação mecânica vm vt protetor sdra'],
    ['mech', 'Mecânica respiratória', 'Respiratory mechanics', 'driving pressure pressão distensão complacência ventilação mecânica vm peep'],
    ['ox', 'Oxigenação · P/F e S/F', 'Oxygenation · P/F and S/F', 'pf sf relação pao2 fio2 spo2 sdra'],
    ['ab', 'Gasometria · ácido-base', 'Blood gases · acid-base', 'gasometria arterial ph acidose alcalose winter paco2 hco3'],
    ['naglic', 'Sódio corrigido pela glicose', 'Glucose-corrected sodium', 'hiperglicemia katz hillier'],
    ['osm', 'Osmolaridade e gap osmolar', 'Osmolarity and osmolar gap', 'osmolalidade tonicidade'],
    ['am', 'Adrogué-Madias · correção do sódio', 'Adrogué-Madias · sodium correction', 'hiponatremia hipernatremia'],
    ['dah', 'Déficit de água livre', 'Free water deficit', 'hipernatremia'],
    ['nacl', 'Preparo de NaCl 3% e 0,45%', 'NaCl preparation · 3% and 0.45%', 'salina hipertônica hipotônica diluição'],
    ['k', 'Potássio · KCl EV', 'Potassium · IV KCl', 'hipocalemia hipercalemia'],
    ['mg', 'Magnésio · MgSO₄ EV', 'Magnesium · IV MgSO₄', 'hipomagnesemia sulfato'],
    ['ca', 'Cálcio corrigido pela albumina', 'Albumin-corrected calcium', 'hipocalcemia hipercalcemia'],
    ['eletro', 'Eletrólitos · reposição por taxa', 'Electrolyte replacement', 'potássio kcl magnésio fosfato cálcio bicarbonato'],
    ['crcl', 'Clearance de creatinina', 'Creatinine clearance', 'cockcroft gault depuração função renal tfg'],
    ['ag', 'Ânion gap e delta-delta', 'Anion gap and delta ratio', 'albumina bicarbonato acidose'],
    ['gcs', 'Escala de coma de Glasgow', 'Glasgow Coma Scale', 'nível consciência tce']
  ];
  tools.forEach(([id, pt, english, terms]) => {
    add('03_Calculadoras_E_Apps/index.html#t-' + id, t(pt, english), calculator,
      [id, pt, english, 'calcular calculadora', terms].join(' '), 5);
  });
  add('calculadoras/sodio-disnatremia.html', t('Sódio e disnatremias', 'Sodium disorders'), calculator, 'hiponatremia hipernatremia', 4);
  add('calculadoras/bicarbonato-albumina.html', t('Bicarbonato e albumina', 'Bicarbonate and albumin'), calculator, 'déficit acidose', 4);
  add('01_Modulos_Clinicos/AVC_Turbo_TEMI/index.html#nihss', 'NIHSS', calculator, 'escala avc stroke', 4);
  add('01_Modulos_Clinicos/AVC_Turbo_TEMI/index.html#tool-abc2', 'ABC/2 · ICH Score', calculator, 'abc2 hic hematoma', 4);
  add('01_Modulos_Clinicos/AVC_Turbo_TEMI/index.html#tool-scales', 'HSA · Fisher, Hunt–Hess, WFNS', calculator, 'hemorragia subaracnoidea', 4);
  add('01_Modulos_Clinicos/Delirium_UTI/index.html#cam-tool', 'CAM-ICU', calculator, 'delirium rass', 4);
  add('questoes/explorar.html', t('Buscar questões, desafios e mnemônicos', 'Find questions, cases and mnemonics'), t('Estudo', 'Study'), 'temi treino', 2);

  // Rank matches in names above exact tags, then loose prefix matches.
  const ignore = new Set(['de','do','da','dos','das','em','na','no','para','e','the','and','of','in']);
  const topRoutes = new Map([
    ['gasometria', '03_Calculadoras_E_Apps/index.html#t-ab'],
    ['temi 800', 'questoes/temi_800_imagens_questoes.html'],
    ['vm', '01_Modulos_Clinicos/Ventilacao_Mecanica/respirasense/index.html'],
    ['npt', 'blog-plantao/nutricao-parenteral-na-uti/index.html'],
    ['derrame', '01_Modulos_Clinicos/AVC_Turbo_TEMI/index.html'],
    ['choque', '01_Modulos_Clinicos/Sepse_Choque_Septico/index.html'],
    ['complexo 360x', 'ecossistema/index.html#sites-publicos'],
    ['360x', 'ecossistema/index.html#sites-publicos']
  ]);
  const score = (item, query, words) => {
    let points = item.priority + (topRoutes.get(query) === item.href ? 100 : 0);
    const name = ' ' + item.name + ' ';
    const terms = ' ' + item.terms + ' ';
    for (const word of words) {
      const match = ' ' + word;
      if (name.includes(match + ' ')) points += 40;
      else if (word.length > 1 && name.includes(match)) points += 28;
      else if (terms.includes(match + ' ')) points += 18;
      else if (word.length > 1 && terms.includes(match)) points += 10;
      else if (word.length >= 4 && item.terms.includes(word)) points += 4;
      else return 0;
    }
    if (item.name === query) points += 100;
    else if (item.name.startsWith(query)) points += 55;
    else if (item.name.includes(query)) points += 15;
    return points;
  };
  const initialStatus = t('Encontre aulas, sites, módulos, cálculos, posts e documentos.', 'Find lessons, sites, modules, calculators, posts and documents.');
  const keyboardHint = matchMedia('(pointer:coarse)').matches ? '' : t(' · Enter abre o primeiro. ↑ ↓ para navegar.', ' · Enter opens the first. ↑ ↓ to navigate.');
  const hint = document.createElement('kbd');
  hint.textContent = /Mac/.test(navigator.platform) ? '⌘ K' : 'Ctrl K';
  hint.className = 'quick-key';
  input.labels[0]?.append(hint);
  input.setAttribute('aria-keyshortcuts', 'Control+k Meta+k');
  input.enterKeyHint = 'go';
  input.maxLength = 180;
  status.textContent = initialStatus;
  const more = document.createElement('button');
  more.type = 'button';
  more.className = 'quick-more';
  more.hidden = true;
  more.setAttribute('aria-controls', list.id);
  list.after(more);
  const extra = document.createElement('div');
  extra.className = 'quick-routes';
  extra.hidden = true;
  more.after(extra);
  const pageSize = 8;
  let limit = pageSize;

  // Keep the same buttons while asynchronous indexes arrive so keyboard focus survives.
  let scope = '';
  const filters = document.createElement('div');
  filters.className = 'quick-filters';
  filters.setAttribute('role', 'group');
  filters.setAttribute('aria-label', t('Filtrar resultados por tipo', 'Filter results by type'));
  filters.hidden = true;
  list.before(filters);
  const kinds = [
    ['', t('Tudo', 'All')], [lessonKind, t('Aulas', 'Lessons')], [ecosystem, 'Sites 360X'],
    [libraryKind, t('Biblioteca', 'Library')], [calculator, t('Cálculos', 'Calculators')], [blogKind, 'Blog']
  ].map(([kind, label]) => {
    const button = document.createElement('button');
    button.type = 'button';
    button.setAttribute('aria-controls', list.id);
    button.addEventListener('click', () => {
      scope = kind;
      limit = pageSize;
      show();
      list.scrollTop = 0;
    });
    filters.append(button);
    return {kind, label, button};
  });

  function linkTo(href, title) {
    const link = document.createElement('a');
    link.href = href;
    link.textContent = title;
    if (href.startsWith('https://')) {
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
      link.append(' ↗');
      link.setAttribute('aria-label', title + t(' · abre em nova aba', ' · opens in a new tab'));
    }
    return link;
  }
  function show() {
    const query = fold(input.value);
    const words = query.split(' ').filter(word => !ignore.has(word));
    const active = list.contains(document.activeElement) || extra.contains(document.activeElement) ? document.activeElement.href : null;
    const moreFocused = document.activeElement === more;
    list.replaceChildren();
    extra.replaceChildren();
    list.hidden = extra.hidden = more.hidden = true;
    filters.hidden = true;
    if (!query) {
      scope = '';
      status.textContent = initialStatus;
      return;
    }
    const matches = [...routes.values()]
      .map(item => ({item, rank:score(item, query, words.length ? words : query.split(' '))}))
      .filter(result => result.rank > 0)
      .sort((a,b) => b.rank - a.rank);
    const counts = new Map();
    for (const {item} of matches) counts.set(item.kind, (counts.get(item.kind) || 0) + 1);
    if (!counts.has(scope)) scope = '';
    filters.hidden = counts.size < 2 || !kinds.some(({kind}) => counts.has(kind));
    for (const {kind, label, button} of kinds) {
      button.hidden = !!kind && !counts.has(kind);
      button.textContent = label + ' (' + (kind ? counts.get(kind) || 0 : matches.length) + ')';
      button.setAttribute('aria-pressed', String(scope === kind));
    }
    const results = scope ? matches.filter(({item}) => item.kind === scope) : matches;
    const count = results.length;
    list.hidden = !count;
    results.slice(0,limit).forEach(({item}) => {
      const row = document.createElement('li');
      const link = linkTo(item.href, item.title);
      const label = document.createElement('small');
      label.textContent = item.kind;
      link.append(label);
      row.append(link);
      list.append(row);
    });
    if (count > limit) {
      more.textContent = t('Mostrar mais', 'Show more') + ' (' + (count - limit) + ')';
      more.hidden = false;
    }
    status.textContent = count
      ? t(count === 1 ? '1 resultado' : count + ' resultados', count === 1 ? '1 result' : count + ' results') + keyboardHint
      : t('Sem resultados rápidos. Tente outra palavra ou amplie a busca.', 'No quick matches. Try another term or broaden your search.');
    const search = new URLSearchParams({q:input.value.trim().slice(0,180)});
    extra.append(
      linkTo('02_Biblioteca_IA_Engine/index.html?' + search, t('Buscar na Biblioteca IA', 'Search the AI Library')),
      linkTo('questoes/explorar.html?' + search, t('Buscar nas questões', 'Search questions'))
    );
    extra.hidden = false;
    if (active) ([...list.querySelectorAll('a'), ...extra.querySelectorAll('a')].find(link => link.href === active) || input).focus();
    if (moreFocused && !more.hidden) more.focus();
  }

  more.addEventListener('click', () => {
    const next = limit;
    limit += pageSize;
    show();
    list.children[next]?.querySelector('a')?.focus();
  });
  input.addEventListener('input', () => {
    scope = '';
    limit = pageSize;
    show();
    list.scrollTop = 0;
  });
  function navigate(event) {
    if (event.isComposing || event.altKey || event.metaKey || event.ctrlKey || event.shiftKey) return;
    const links = [...list.querySelectorAll('a'), ...(more.hidden ? [] : [more]), ...extra.querySelectorAll('a')];
    if (event.key === 'Escape' && input.value) {
      event.preventDefault();
      input.value = '';
      input.focus();
      show();
    } else if (event.key === 'Enter' && event.target === input && !list.hidden) {
      event.preventDefault();
      list.querySelector('a')?.click();
    } else if (links.length && ['ArrowDown','ArrowUp'].includes(event.key)) {
      const current = links.indexOf(event.target);
      const next = current + (event.key === 'ArrowDown' ? 1 : -1);
      event.preventDefault();
      (links[next] || input).focus();
    }
  }
  input.closest('.quick-finder').addEventListener('keydown', navigate);
  document.addEventListener('keydown', event => {
    if (event.defaultPrevented || event.isComposing || event.altKey || event.shiftKey ||
        !(event.ctrlKey || event.metaKey) || event.key.toLowerCase() !== 'k') return;
    if (event.target.closest('input, textarea, select, [contenteditable]') ||
        document.querySelector('[role="dialog"]:not([hidden]):not([aria-hidden="true"]), .nav.menu-open, .nav-group[open]')) return;
    event.preventDefault();
    input.focus();
    input.scrollIntoView({block:'center'});
  });

  // Use the home feed already requested by the blog. Five static links remain if offline.
  function indexBlog() {
    if (!Array.isArray(feed?.searchPosts)) return;
    feed.searchPosts.forEach(post => {
      if (!post || typeof post.slug !== 'string' || !/^[a-z0-9-]+$/.test(post.slug)) return;
      const href = 'blog-plantao/' + post.slug + '/index.html';
      if (href !== post.url) return;
      add(href, post.title, blogKind, [post.slug, post.tema, tags(post), 'artigo post'].join(' '), 4);
    });
    if (input.value) show();
  }
  feed?.addEventListener('posts-ready', indexBlog);
  indexBlog();

  // Load the broader indexes on demand. No search terms are sent while typing.
  const requested = new Set();
  async function read(path, consume) {
    if (requested.has(path)) return;
    requested.add(path);
    try {
      const response = await fetch(path, {credentials:'same-origin'});
      if (!response.ok) throw new Error('Index unavailable');
      consume(await response.json());
      if (input.value) show();
    } catch (_) { requested.delete(path); }
  }
  function expandIndex() {
    read('canal/data/aulas.json', data => {
      if (data?.schemaVersion !== 1 || !Array.isArray(data.aulas)) return;
      for (const lesson of data.aulas) {
        if (typeof lesson?.slug !== 'string' || !/^[a-z0-9-]{2,100}$/.test(lesson.slug)) continue;
        add('canal/index.html#' + lesson.slug, lesson.titulo, lessonKind,
          [lesson.slug, lesson.resumo, lesson.trilha, 'aula video videoaula slides apostila pdf lesson youtube'].join(' '), 2);
      }
    });
    read('ecossistema/data/sites-360x.json', data => {
      if (!Array.isArray(data.projects)) return;
      for (const project of data.projects) {
        if (!project || typeof project.id !== 'string' || !/^[a-z0-9-]{2,100}$/.test(project.id)) continue;
        add('ecossistema/index.html#site-' + project.id, project.title, ecosystem, [project.id, project.category, project.description, 'site projeto complexo'].join(' '), 3);
      }
    });
    read('02_Biblioteca_IA_Engine/data/biblioteca_documentos_manifest.json', data => {
      if (!Array.isArray(data.files)) return;
      for (const item of data.files) {
        if (!['preview-only','original-public'].includes(item?.publicationMode)) continue;
        if (typeof item.id !== 'string' || !/^[\w-]+$/.test(item.id)) continue;
        add('02_Biblioteca_IA_Engine/index.html?doc=' + encodeURIComponent(item.id), item.title, libraryKind, [item.theme, tags(item), item.extension].join(' '), 1);
      }
    });
  }
  input.addEventListener('focus', expandIndex);
  window.addEventListener('online', () => {
    if (input.value || document.activeElement === input) expandIndex();
  });
  if (input.value || document.activeElement === input) {
    expandIndex();
    show();
  }
})();
