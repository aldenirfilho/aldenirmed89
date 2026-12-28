"""Regressões de atualização e uso offline de índices, buscas e páginas públicas."""

from pathlib import Path
import shutil
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]

WORKER_SCENARIOS = r'''
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

const manifests = [
  'biblioteca_catalogo.json',
  'biblioteca_documentos_manifest.json',
  'biblioteca_previews.json',
  'biblioteca_brain_connections.json',
  'biblioteca_inbox_manifest_auto.json',
  'biblioteca_taxonomia_temas.json',
  'livros_360x_publicacao.json'
];

function worker(scope) {
  const entries = new Map(), events = {}, requests = [];
  const origin = new URL(scope).origin;
  let network = 'online', storageFailure, writes = 0;
  const key = request => typeof request === 'string' ? request : request.url;
  const cache = {
    addAll: async paths => {
      for (const request of paths) {
        assert.equal(request.cache, 'reload');
        assert.ok(request.url.startsWith(scope));
        const path = './' + decodeURIComponent(request.url.slice(scope.length));
        assert.ok(fs.existsSync(path.split('?')[0]), 'Missing shell asset: ' + path);
        entries.set(new URL(path, scope).href, new Response(path));
      }
    },
    add: async () => { throw new Error('optional download failed'); },
    match: async request => entries.get(key(request))?.clone(),
    put: async (request, response) => {
      writes++;
      if (storageFailure === 'put') throw new Error('quota exceeded');
      entries.set(key(request), response.clone());
    }
  };
  const sandbox = {
    URL, Request, Response, Headers,
    self: {
      location: {href: scope + 'sw.js', origin},
      registration: {scope},
      skipWaiting: async () => {},
      addEventListener: (name, listener) => { events[name] = listener; }
    },
    caches: {open: async () => {
      if (storageFailure === 'open') throw new Error('storage disabled');
      return cache;
    }, match: cache.match},
    fetch: async (request, options) => {
      requests.push({url: key(request), options});
      if (network === 'offline') throw new Error('network offline');
      const response = Response.json(
        {edition: 'new', items: ['lattes2026']},
        {status: network === 'unavailable' ? 503 : 200}
      );
      Object.defineProperty(response, 'type', {value: 'basic'});
      return response;
    }
  };
  vm.runInNewContext(fs.readFileSync('sw.js', 'utf8'), sandbox);
  return {
    entries, requests,
    install: () => {
      let installed;
      events.install({waitUntil: promise => { installed = promise; }});
      return installed;
    },
    writes: () => writes,
    failStorage: operation => { storageFailure = operation; },
    network: state => { network = state; },
    get: (path, init) => {
      let response;
      const request = new Request(new URL(path, scope), init?.mode === 'navigate' ? undefined : init);
      if (init?.mode === 'navigate') Object.defineProperty(request, 'mode', {value:'navigate'});
      events.fetch({request, respondWith: value => { response = value; }});
      return response;
    }
  };
}

async function run(scenario) {
  for (const scope of ['https://example.com/aldenirmed89/', 'https://example.com/']) {
    if (scenario === 'online') {
      for (const filename of manifests) {
        const state = worker(scope);
        const path = '02_Biblioteca_IA_Engine/data/' + filename + '?release=20261018';
        const url = new URL(path, scope).href;
        state.entries.set(url, Response.json({edition: 'old', items: []}));
        assert.equal((await (await state.get(path)).json()).edition, 'new', filename);
        assert.equal(state.requests.length, 1, filename);
        assert.equal(state.requests[0].options.cache, 'no-store', filename);
        assert.equal((await state.entries.get(url).clone().json()).edition, 'new', filename);
        state.network('offline');
        assert.equal((await (await state.get(path)).json()).edition, 'new', filename);
      }
    } else if (scenario === 'offline') {
      for (const filename of manifests) {
        const state = worker(scope);
        const path = '02_Biblioteca_IA_Engine/data/' + filename;
        const url = new URL(path, scope).href;
        state.entries.set(url, Response.json({edition: 'saved'}));
        for (const failure of ['offline', 'unavailable']) {
          state.network(failure);
          assert.equal((await (await state.get(path)).json()).edition, 'saved', filename);
          assert.equal((await state.entries.get(url).clone().json()).edition, 'saved', filename);
        }
        state.entries.delete(url);
        state.entries.set('./offline.html', new Response('<html>offline</html>'));
        state.network('offline');
        await assert.rejects(state.get(path), /network offline/, filename);
      }
    } else if (scenario === 'study') {
      for (const path of ['data/mnemonicos.json','data/desafios.json','data/study-search.json','questoes/data/hub_qbanks.js',
                          'canal/data/aulas.json', 'ecossistema/data/catalog.json',
                          'ecossistema/data/sites-360x.json', 'ecossistema/data/mapa-conexoes.json']) {
        const state=worker(scope),url=new URL(path,scope).href;
        state.entries.set(url,Response.json({edition:'old'}));
        assert.equal((await (await state.get(path)).json()).edition,'new',path);
        assert.equal(state.requests[0].options.cache,'no-store',path);
        state.network('offline');
        assert.equal((await (await state.get(path)).json()).edition,'new',path);
      }
    } else if (scenario === 'ecosystem-shell') {
      const state = worker(scope);
      await state.install();
      state.network('offline');
      const navigation = {mode: 'navigate'};
      for (const dir of ['ecossistema/', 'canal/']) {
        for (const path of [dir, dir + 'index.html', dir + '?q=abc', dir + 'index.html?q=abc']) {
          assert.equal(await (await state.get(path, navigation)).text(), './' + dir + 'index.html', path);
        }
      }
      for (const path of [
        'assets/site-navigation.js', 'assets/site-navigation.css',
        'ecossistema/assets/styles.css?v=turbo-360x-20261228',
        'ecossistema/assets/app.js?v=20261228',
        'canal/data/aulas.json',
      ]) {
        assert.equal(await (await state.get(path)).text(), './' + path);
      }
    } else if (scenario === 'search-navigation') {
      const state = worker(scope);
      const navigation = {mode: 'navigate'};
      for (const path of ['index.html', 'questoes/explorar.html', 'ecossistema/mapa.html',
                          'ecossistema/painel.html', '02_Biblioteca_IA_Engine/index.html']) {
        const linked = path + '?q=busca%20pessoal&filtro=tema';
        const url = new URL(path, scope).href;
        state.entries.set(url, new Response(path));
        state.network('online');
        assert.equal((await (await state.get(linked, navigation)).json()).edition, 'new');
        assert.equal(state.writes(), 0, path);
        state.network('offline');
        assert.equal(await (await state.get(linked, navigation)).text(), path);
      }
    } else if (scenario === 'storage-failure') {
      for (const operation of ['open', 'put']) {
        const state = worker(scope);
        state.failStorage(operation);
        for (const [path, init] of [
          ['canal/index.html', {mode: 'navigate'}],
          ['canal/data/aulas.json', {}],
          ['ecossistema/assets/app.js?v=20261228', {}],
        ]) {
          const url = new URL(path, scope).href;
          if (!path.includes('/assets/')) state.entries.set(url, Response.json({edition: 'old'}));
          assert.equal((await (await state.get(path, init)).json()).edition, 'new', path);
          if (state.entries.has(url)) assert.equal((await state.entries.get(url).clone().json()).edition, 'old');
        }
        assert.equal(state.writes(), operation === 'put' ? 3 : 0);
      }
    } else if (scenario === 'temi-navigation') {
      const state = worker(scope);
      const path = 'questoes/temi_800_imagens_questoes.html';
      const canonical = new URL(path, scope).href;
      const linked = path + '?qid=TEMI-800-008';
      state.entries.set(canonical, new Response('TEMI bank'));
      state.entries.set('./offline.html', new Response('Offline fallback'));
      const navigation = {mode: 'navigate'};
      assert.equal((await (await state.get(linked, navigation)).json()).edition, 'new');
      assert.ok(!state.entries.has(new URL(linked, scope).href));
      state.network('offline');
      assert.equal(await (await state.get(linked, navigation)).text(), 'TEMI bank');
      assert.equal(await (await state.get('other/' + linked, navigation)).text(), 'Offline fallback');
      state.entries.delete(canonical);
      assert.equal(await (await state.get(linked, navigation)).text(), 'Offline fallback');
    } else if (scenario === 'static') {
      const paths = [
        'assets/site-navigation.css',
        '02_Biblioteca_IA_Engine/previews/docx-0123456789abcdef0123.html',
        '02_Biblioteca_IA_Engine/data/biblioteca_ingestao_20260911.json',
        'data/unrelated.json',
        'other/02_Biblioteca_IA_Engine/data/biblioteca_catalogo.json'
      ];
      for (const path of paths) {
        const state = worker(scope);
        state.entries.set(new URL(path, scope).href, new Response('cached static'));
        assert.equal(await (await state.get(path)).text(), 'cached static', path);
        assert.equal(state.requests.length, 0, path);
      }
    } else if (scenario === 'guards') {
      const state = worker(scope);
      const canonical = '02_Biblioteca_IA_Engine/data/biblioteca_catalogo.json';
      assert.equal(state.get(canonical, {method: 'POST'}), undefined);
      assert.equal(state.get('https://external.example/' + canonical), undefined);
      assert.equal(state.requests.length, 0);
      const path = 'assets/site-navigation.css';
      state.entries.set(new URL(path, scope).href, new Response('cached static'));
      const response = await state.get(path, {headers: {range: 'bytes=0-20'}});
      assert.equal((await response.json()).edition, 'new');
      assert.equal(state.requests.length, 1);
    } else {
      throw new Error('Unknown scenario: ' + scenario);
    }
  }
}

run(process.argv[1]).catch(error => { console.error(error); process.exit(1); });
'''


class LibraryCacheFreshnessTests(unittest.TestCase):
    def run_scenario(self, scenario):
        node = shutil.which('node')
        if not node:
            self.skipTest('Node.js indisponível para executar o service worker em VM')
        result = subprocess.run(
            [node, '-e', WORKER_SCENARIOS, scenario],
            cwd=ROOT, capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_canonical_manifests_replace_stale_cache_from_network(self):
        self.run_scenario('online')

    def test_canonical_manifests_keep_offline_json_and_reject_html_fallback(self):
        self.run_scenario('offline')

    def test_study_catalogs_update_and_keep_offline_fallback(self):
        self.run_scenario('study')

    def test_ecosystem_and_channel_work_offline_even_if_optional_downloads_fail(self):
        self.run_scenario('ecosystem-shell')

    def test_navigation_searches_use_offline_pages_without_caching_query_keys(self):
        self.run_scenario('search-navigation')

    def test_storage_errors_preserve_live_navigation_manifest_and_asset_responses(self):
        self.run_scenario('storage-failure')

    def test_offline_temi_question_links_reuse_canonical_page(self):
        self.run_scenario('temi-navigation')

    def test_static_assets_and_unrelated_json_keep_cache_first(self):
        self.run_scenario('static')

    def test_origin_method_and_range_guards_remain_effective(self):
        self.run_scenario('guards')


if __name__ == '__main__':
    unittest.main()
