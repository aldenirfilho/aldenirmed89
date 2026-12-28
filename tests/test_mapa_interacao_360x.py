"""Navegação do mapa com os dados públicos locais, sem tráfego de rede."""
import json
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "ecossistema"


class MapaInteracaoTests(unittest.TestCase):
    def test_same_categories_with_and_without_javascript(self):
        html = (ROOT / "mapa.html").read_text(encoding="utf-8")
        directory = json.loads((ROOT / "data/sites-360x.json").read_text(encoding="utf-8"))
        sections = re.findall(r'<h3 id="links[^"]+"><span[^>]+></span>(.*?)</h3>\s*<ul>(.*?)</ul>', html, re.S)
        direct = [(url, name) for name, body in sections for url in re.findall(r'<a href="([^"]+)"', body)]
        self.assertCountEqual(direct, [(p["url"], p["category"]) for p in directory["projects"]])

    def test_return_to_search_result_and_follow_related_projects(self):
        script = r"""
const fs = require("node:fs"), vm = require("node:vm"), assert = require("node:assert/strict");
const elements = new Map(), visited = [];
class Element {
  constructor() {
    this.children = []; this.dataset = {}; this.events = {};
    this.style = {setProperty() {}, removeProperty() {}};
    this.classList = {add() {}, remove() {}};
  }
  set id(value) { elements.set(value, this); this.key = value; }
  setAttribute(key, value) { this[key] = value; }
  addEventListener(type, fn) { this.events[type] = fn; }
  append(...items) { this.children.push(...items); }
  replaceChildren(...items) { this.children = items; }
  focus() { document.activeElement = this; }
  scrollIntoView() { visited.push(this.key); }
}
const get = id => elements.get(id);
for (const [, id] of fs.readFileSync("mapa.html", "utf8").matchAll(/id="([^"]+)"/g)) new Element().id = id;
const document = {documentElement: new Element(), getElementById: get,
  createElement: () => new Element(), createElementNS: () => new Element()};
const window = new Element(), location = new URL("https://example.org/mapa.html#projeto=blog-plantao&vista=lista");
const previous = [];
const history = {
  replaceState(a,b,url){ location.href = new URL(url,location); },
  pushState(a,b,url){ previous.push(location.hash); this.replaceState(a,b,url); }
};
const fetch = async path => ({ok:true, json: async () => JSON.parse(fs.readFileSync(path,"utf8"))});
vm.runInNewContext(fs.readFileSync("assets/mapa.js","utf8"), {window, document, location,
  navigator:{}, fetch, history, URL, URLSearchParams, matchMedia:()=>({matches:false})});
setImmediate(() => {
  assert.equal(visited.at(-1), "mapDetails");
  assert.equal(document.activeElement, get("detailTitle"));
  const directoryUrl = () => get("detailBody").children.find(e => e.href?.includes("#site-"))?.href;
  assert.equal(directoryUrl(), "./index.html#site-blog-plantao");
  get("returnProject").events.click();
  assert.equal(document.activeElement, get("row-blog-plantao"));
  get("returnSearch").events.click();
  assert.equal(document.activeElement, get("mapSearch"));
  const input = value => get("mapSearch").events.input({target:{value}});
  const enter = () => get("mapSearch").events.keydown({key:"Enter", preventDefault() {}});
  input("atlas rochas");
  assert.equal(get("projectList").children[0].children[0].dataset.project, "atlas-rochas");
  input("PLANTAO    blog");
  assert.equal(get("projectList").children.length, 1);
  enter();
  assert.equal(directoryUrl(), "./index.html#site-blog-plantao");
  const walk = el => [el, ...el.children.flatMap(walk)];
  walk(get("detailBody")).find(e => e.dataset.related === "respiracrit").events.click();
  assert.equal(directoryUrl(), "./index.html#site-respiracrit");
  location.hash = previous.pop();
  window.events.hashchange();
  assert.equal(directoryUrl(), "./index.html#site-blog-plantao");
  assert.equal(get("mapSearch").value,"PLANTAO    blog");
  location.hash = previous.pop();
  window.events.hashchange();
  assert.equal(document.activeElement, get("row-blog-plantao"));
  get("mapView").events.click();
  enter();
  get("returnProject").events.click();
  assert.equal(document.activeElement, get("node-blog-plantao"));
  input("atlas");
  enter();
  assert.equal(document.activeElement.dataset.nodeKey, get("projectList").children[0].children[0].dataset.project);
  assert.equal(get("detailTools").hidden,true);
});
"""
        result = subprocess.run(["node", "-e", script], cwd=ROOT, capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
