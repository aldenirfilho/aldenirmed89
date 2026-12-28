"""Conexões e comportamento da busca do painel sem depender de rede ou navegador."""
import json
import subprocess
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PANEL = ROOT / "ecossistema"


class CardLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cards = {}
        self.current = None

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag == "article" and fields.get("id"):
            self.current = fields["id"]
            self.cards[self.current] = {"links": [], "terms": fields.get("data-terms", "")}
        elif tag == "a" and self.current:
            self.cards[self.current]["links"].append(fields.get("href"))

    def handle_endtag(self, tag):
        if tag == "article":
            self.current = None


class PanelTests(unittest.TestCase):
    def test_static_cards_keep_public_urls_and_link_to_the_same_destination(self):
        parser = CardLinks()
        parser.feed((PANEL / "painel.html").read_text(encoding="utf-8"))
        sites = json.loads((PANEL / "data/sites-360x.json").read_text(encoding="utf-8"))
        for site in sites["projects"]:
            dest = site["id"]
            links = parser.cards[f"destino-{dest}"]["links"]
            self.assertIn(site["url"], links)
            self.assertIn(f"./index.html#site-{dest}", links)
            self.assertIn(f"./mapa.html#projeto={dest}", links)
        catalog = json.loads((PANEL / "data/catalog.json").read_text(encoding="utf-8"))
        for project in catalog["projects"]:
            terms = parser.cards[project["id"]]["terms"]
            for alias in project.get("aliases", []):
                self.assertIn(alias, terms)

    def test_filtering_navigation_and_keyboard(self):
        script = r"""
const assert = require("node:assert/strict");
let focused;
const make = (id, dataset={}) => ({
  id, dataset, value: "", events: {}, focus(){focused=this.id}, scrollIntoView(){},
  addEventListener(type, cb){this.events[type]=cb}
});
const dom = {};
const byId = id => dom[id] ||= make(id);
const kind=byId("panelKind"), root=byId("panelRoot"), search=byId("panelSearch");
kind.value=root.value="all";
const project = make("p002-turbo-temi",{kind:"initiatives",root:"educacao",terms:"Oráculo TEMI"});
const site = make("destino-atlas-rochas",{kind:"sites"});
project.querySelectorAll=()=>[{textContent:"Preparação intensiva"}];
site.querySelectorAll=()=>[{textContent:"Geo 360X"}];
const back=make("back"), jump=make("jump");
const groups=[make("iniciativas",{section:"initiatives"}),make("destinos",{section:"sites"}),make("area",{rootGroup:"educacao"})];
for (const g of groups) {
  const entry = g.id==="destinos"?site:project;
  g.querySelectorAll=()=>entry.hidden?[]:[entry];
  g.querySelector=key=>byId(g.id+key);
  const link=byId('a[href="#'+g.id+'"]');
  link.querySelector=()=>byId(g.id+"Badge");
}
jump.querySelector=byId;
global.document={
  getElementById:byId,querySelector:()=>jump,
  querySelectorAll:s=>({".entry[data-kind]":[project,site],"[data-root-group]":[groups[2]],
    "[data-section]":groups.slice(0,2),'a[href="#explorar"]':[back]})[s]
};
global.window=make("window");
require("./ecossistema/assets/painel.js");
const event={preventDefault(){}};
search.value="temi   ORACULO";
search.events.input();
assert.ok(!project.hidden && site.hidden && groups[1].hidden);
assert.ok(byId('a[href="#destinos"]').hidden);
assert.equal(byId("iniciativasBadge").textContent,1);
byId("panelFilters").events.submit(event);
assert.equal(focused,project.id);
back.events.click(event);
assert.equal(focused,"panelSearch");
assert.equal(search.value,"temi   ORACULO");
search.value="";root.value="educacao";root.events.change();
assert.ok(!project.hidden && site.hidden);
kind.value="sites";kind.events.change();
assert.ok(root.disabled && !site.hidden && project.hidden);
search.value="rochas atlas";search.events.input();
assert.ok(!site.hidden);
search.value="ausente";search.events.input();
assert.ok(jump.hidden && !byId("panelEmpty").hidden);
byId("panelClear").events.click();
assert.ok(!jump.hidden && !site.hidden && !project.hidden && !root.disabled);
assert.equal(focused,"panelSearch");
"""
        proc = subprocess.run(["node", "-e", script], capture_output=True, text=True, cwd=ROOT, timeout=15)
        self.assertEqual(proc.returncode, 0, proc.stderr)


if __name__ == "__main__":
    unittest.main()
