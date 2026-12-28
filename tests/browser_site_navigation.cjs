/* Serve the checkout locally, then run BASE_URL=http://127.0.0.1:8797/ node tests/browser_site_navigation.cjs */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const {aulas} = require('../canal/data/aulas.json');
const {posts} = require('../blog-plantao/data/posts.json');
const base = new URL(process.env.BASE_URL || 'http://127.0.0.1:8797/');
const calculators = '03_Calculadoras_E_Apps/index.html';
const tools = [...fs.readFileSync(path.join(__dirname,'..',calculators),'utf8').matchAll(/class="tool" id="(t-[\w-]+)"/g)];
const files = [
  {id:'public', title:'Prévias QA', publicationMode:'preview-only'},
  {id:'approved', title:'Prévias QA', publicationMode:'original-public'},
  {id:'private', title:'Prévias QA'},
  {id:'unknown', title:'Prévias QA', publicationMode:'private'},
  {id:'bad?param=1', title:'Prévias QA', publicationMode:'original-public'}
];

async function check(browser, width) {
  const mobile = width === 390;
  const context = await browser.newContext({
    viewport:{width,height:844}, hasTouch:mobile, isMobile:mobile, serviceWorkers:'block', reducedMotion:'reduce'
  });
  try {
    const page = await context.newPage();
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    let requests = 0;
    let release;
    const manifestReady = new Promise(resolve => {release = resolve;});
    await page.route('**/*', async route => {
      const url = new URL(route.request().url());
      if (url.origin !== base.origin) return route.abort();
      if (url.pathname.endsWith('/biblioteca_documentos_manifest.json')) {
        requests++;
        await manifestReady;
        return route.fulfill({json:{files}});
      }
      return route.continue();
    });
    await page.goto(base.href, {waitUntil:'domcontentloaded'});
    const input = page.locator('#quickSearch');
    const links = page.locator('#quickResults a');
    const more = page.locator('.quick-more');
    const hrefs = () => links.evaluateAll(nodes => nodes.map(a => a.getAttribute('href')));
    const focused = locator => locator.evaluate(el => el.matches(':focus'));
    const search = async query => {await input.fill(query); return hrefs();};

    await page.waitForFunction(() => !!document.querySelector('#blog-plantao').searchPosts);
    assert.equal(requests,0);
    if (mobile) await input.tap();
    else await page.keyboard.press('Control+k');
    assert(await focused(input));
    await input.fill('Atlas');
    await page.locator('#quickResults a[href*="#site-atlas-"]').first().waitFor();
    await input.fill('previas qa');
    await input.press('ArrowDown');
    release();
    await links.nth(1).waitFor();
    assert(await focused(page.locator('.quick-routes a').first()), 'late indexes must preserve focus');
    assert.deepEqual(await hrefs(),['public','approved'].map(id => '02_Biblioteca_IA_Engine/index.html?doc=' + id));
    assert.equal(requests,1);

    for (const post of posts) assert.equal((await search(post.title))[0],post.url,post.slug);
    for (const [query,target] of Object.entries({
      'painel de visitantes':'18_Centro_Tripulacao/painel-visitas.html',
      'blog':'blog-plantao/index.html',
      'complexo 360x':'ecossistema/index.html#sites-publicos',
      'nexus brasil':'ecossistema/index.html#site-nexus-brasil',
      'atlas rochas':'ecossistema/index.html#site-atlas-rochas',
      'temi 800':'questoes/temi_800_imagens_questoes.html',
      'NORA':calculators+'#t-dva',
      'gasometria':calculators+'#t-ab',
      'derrame':'01_Modulos_Clinicos/AVC_Turbo_TEMI/index.html',
      'ABC/2':'01_Modulos_Clinicos/AVC_Turbo_TEMI/index.html#tool-abc2',
      'sepsis':'01_Modulos_Clinicos/Sepse_Choque_Septico/index.html',
      'NPT':'blog-plantao/nutricao-parenteral-na-uti/index.html'
    })) assert.equal((await search(query))[0],target,query);

    await input.fill('gasometria');
    const lessons = page.locator('.quick-filters button').filter({hasText:'Aulas'});
    await lessons.click();
    assert.equal(await lessons.getAttribute('aria-pressed'),'true');
    assert((await hrefs()).every(href => href.startsWith('canal/index.html#')));
    for (const lesson of aulas) assert.equal((await search(lesson.titulo))[0],'canal/index.html#'+lesson.slug);
    await input.fill('calculadora');
    assert.equal(await links.count(),8);
    while (await more.isVisible()) {
      const before = await links.count();
      await more.click();
      assert(await links.count() > before);
      assert(await focused(links.nth(before)));
    }
    const all = await hrefs();
    assert.equal(all.length,new Set(all).size);
    assert(tools.length >= 21);
    for (const [,id] of tools) assert(all.includes(calculators+'#'+id),id);

    await input.fill('nutricao');
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
    assert(await page.locator('#quickResults').evaluate(el => el.scrollWidth <= el.clientWidth + 1));
    await input.press('ArrowDown');
    assert(await focused(links.first()));
    await page.keyboard.press('ArrowDown');
    assert(await focused(links.nth(1)));
    await page.keyboard.press('ArrowUp');
    assert(await focused(links.first()));
    await page.keyboard.press('Escape');
    assert(await focused(input));
    assert.equal(await input.inputValue(), '');
    assert.equal(await links.count(),0);
    const unmatched = '<img src=x> & q=example';
    assert.deepEqual(await search(unmatched),[]);
    const fallback = await page.locator('.quick-routes a').evaluateAll(nodes => nodes.map(a => a.href));
    assert.equal(fallback.length,2);
    for (const href of fallback) {
      assert.equal(new URL(href).origin,base.origin);
      assert.deepEqual([...new URL(href).searchParams],[['q',unmatched]]);
    }
    await input.fill('glasgow');
    if (mobile) await links.first().tap();
    else await input.press('Enter');
    await page.waitForURL('**/'+calculators+'#t-gcs');
    await page.locator('#t-gcs details[open]').waitFor();
    let finishCatalog;
    const delay = new Promise(resolve => {finishCatalog = resolve;});
    await page.route('**/ecossistema/data/catalog.json', async route => {
      await delay;
      await route.continue();
    });
    await page.goto(new URL('ecossistema/index.html#sites-publicos', base).href, {waitUntil:'domcontentloaded'});
    const catalog = page.locator('#searchInput');
    await catalog.fill('temi banco');
    finishCatalog();
    await page.locator('#projectGrid .project-card').first().waitFor();
    const directory = page.locator('#sitesSearch');
    const related = page.locator('#sitesGrid .site-paths a');
    await related.first().waitFor({state:'attached'});
    const {connections} = require('../ecossistema/data/mapa-conexoes.json');
    const {projects} = require('../ecossistema/data/sites-360x.json');
    assert.equal(await related.count(),connections.length*2);
    assert.equal(await page.locator('#sitesGrid .site-card').count(),projects.length);
    assert.equal(await page.locator('#sitesGrid [data-related-site]').count(),3);
    const overflow = () => page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    assert(await overflow() <= 1,'directory overflow');
    await directory.fill('antitese anjo');
    await directory.press('Enter');
    assert(await focused(page.locator('#site-realmetaverso')));
    await directory.fill('rochas atlas');
    const geo = page.locator('#site-atlas-rochas');
    await geo.locator('summary').click();
    const neighbor = geo.locator('.site-paths a').first();
    const target = await neighbor.getAttribute('href');
    await neighbor.click();
    await page.waitForFunction(id => document.activeElement.id === id, target.slice(1));
    await page.goBack();
    await page.waitForFunction(() => document.querySelectorAll('#sitesGrid .site-card').length === 1);
    assert.equal(await directory.inputValue(),'rochas atlas');
    await geo.locator('a[href*="painel.html"]').click();
    await page.locator('#destino-atlas-rochas').waitFor();
    assert(await overflow() <= 1,'panel overflow');
    await page.locator('#panelSearch').fill('brasil nexus');
    const brazil = page.locator('#destino-nexus-brasil');
    await brazil.locator('a[href*="mapa.html"]').click();
    await page.waitForFunction(() => document.querySelector('#detailTitle')?.textContent.includes('Brasil'));
    assert(await overflow() <= 1,'map overflow');
    await page.locator('#mapDetails a[href$="#site-nexus-brasil"]').click();
    await page.waitForFunction(() => document.activeElement.id === 'site-nexus-brasil');
    assert.deepEqual(errors,[]);
    console.log('PASS',width+'px',posts.length,'posts',tools.length,'calculators');
  } finally {
    await context.close();
  }
}

(async () => {
  const browser = await chromium.launch({
    executablePath:process.env.CHROMIUM_EXECUTABLE,
    channel:!process.env.CHROMIUM_EXECUTABLE && process.platform === 'darwin' ? 'chrome' : undefined
  });
  try {
    for (const width of [390,1280]) await check(browser,width);
  } finally {
    await browser.close();
  }
})().catch(error => {console.error(error);process.exitCode=1;});
