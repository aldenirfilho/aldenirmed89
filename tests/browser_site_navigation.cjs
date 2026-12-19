/* Serve the checkout locally, then run BASE_URL=http://127.0.0.1:8797/ node tests/browser_site_navigation.cjs */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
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
      'NORA':calculators+'#t-dva',
      'gasometria':calculators+'#t-ab',
      'derrame':'01_Modulos_Clinicos/AVC_Turbo_TEMI/index.html',
      'ABC/2':'01_Modulos_Clinicos/AVC_Turbo_TEMI/index.html#tool-abc2',
      'sepsis':'01_Modulos_Clinicos/Sepse_Choque_Septico/index.html',
      'NPT':'blog-plantao/nutricao-parenteral-na-uti/index.html'
    })) assert.equal((await search(query))[0],target,query);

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
