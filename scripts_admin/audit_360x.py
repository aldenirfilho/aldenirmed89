#!/usr/bin/env python3
"""Agentes de leitura do AldenirMed 360X. Não fazem build, correções ou publicação."""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import unquote, urlsplit
from urllib.request import HTTPRedirectHandler, build_opener
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))

from scripts import validate_routes
from scripts_admin.audit_public_links import Page
from scripts_admin.svg_safety import validate_svg_file

ORIGIN = "https://aldenirfilho.github.io"
BASE = ORIGIN + "/aldenirmed89/"
COUNTER = "https://aldenirrochadeoliveirafilho1989.goatcounter.com/counter/TOTAL.json"
BLOG = "blog-plantao/data/posts.json"
MESSAGES = "mensagens-que-importam/index.html"
SITES = "ecossistema/data/sites-360x.json"
DAILY = "18_Centro_Tripulacao/data/daily-visits.json"
PANEL = "18_Centro_Tripulacao/painel-visitas.html"
CORE = "./18_Centro_Tripulacao/assets/daily-metrics-core.js"


class Document(Page):
    """Amplia o leitor do validador de links para capas e catálogos embutidos."""

    def __init__(self, text):
        self.covers, self.catalogs = [], {}
        self.current = None
        self.viewport = False
        super().__init__(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        super().handle_starttag(tag, attrs)
        a = dict(attrs)
        if tag == "img" and "post-cover" in (a.get("class") or "").split():
            self.covers.append(a)
        if tag == "meta" and a.get("name") == "viewport" and "width=device-width" in (a.get("content") or ""):
            self.viewport = True
        if tag == "script" and a.get("type") == "application/json":
            self.current = a.get("id")

    def handle_data(self, data):
        if self.current:
            self.catalogs[self.current] = data

    def handle_endtag(self, tag):
        if tag == "script":
            self.current = None


class Direct(HTTPRedirectHandler):
    # Nunca seguir redirecionamento de um destino cadastrado para outro servidor.
    def redirect_request(self, *args):
        return None


def probe(url):
    """GET parcial, sem cookies. Limitar aos sites públicos do proprietário."""
    parsed = urlsplit(url)
    if url != COUNTER and (
        parsed.scheme != "https" or parsed.netloc != parsed.hostname
        or not (parsed.hostname in {"aldenirfilho.github.io", "passagem-plantao-uti.vercel.app"}
                or re.fullmatch(r"[a-z0-9-]+\.aldenirmed\.chatgpt\.site", parsed.hostname or ""))
        or parsed.query or parsed.fragment or not re.fullmatch(r"/[A-Za-z0-9_./-]*", parsed.path)
        or ".." in parsed.path
    ):
        return "fora da lista de consultas"
    try:
        with build_opener(Direct).open(url, timeout=8) as response:
            if url == COUNTER:
                code = "const input = JSON.parse(require('fs').readFileSync(0, 'utf8')); " \
                       f"if (require('{CORE}').parseCount(input) === null) process.exit(1)"
                result = subprocess.run(["node", "-e", code], input=response.read(4096),
                                        cwd=ROOT, capture_output=True, timeout=8)
                if result.returncode:
                    return "formato não reconhecido"
                if response.headers.get("Access-Control-Allow-Origin") not in ("*", ORIGIN):
                    return "revisar permissão de leitura no navegador"
            elif not response.read(128):
                return "resposta vazia"
            return "ok"
    except HTTPError as exc:
        exc.close()
        return f"HTTP {exc.code}"
    except (OSError, ValueError, TypeError, KeyError, subprocess.TimeoutExpired):
        return "resposta inconclusiva"


class Audit:
    def __init__(self, root=ROOT, online=False):
        self.root = root.resolve()
        self.online = online
        self.summary, self.findings = {}, []
        self.agent = ""

    def flag(self, target, action, level="P1"):
        self.findings.append(dict(agent=self.agent, priority=level, target=target, action=action))

    def read(self, name):
        return json.loads((self.root / name).read_text(encoding="utf-8"))

    def document(self, name):
        return Document((self.root / name).read_text(encoding="utf-8"))

    def check(self, script, *args):
        result = subprocess.run([sys.executable, f"scripts_admin/{script}.py", *args],
                                cwd=self.root, capture_output=True, timeout=60)
        if result.returncode:
            self.flag(script, f"Revisar a saída de python3 scripts_admin/{script}.py {' '.join(args)}.")

    def routes(self):
        manifest = self.read("data/site_manifest.json")
        checks = (validate_routes.validate_manifest(manifest, self.root)
                  + validate_routes.validate_aliases(self.read("data/route_aliases.json"), self.root)
                  + validate_routes.validate_required_public_files(self.root))
        self.summary["rotas e fontes"] = len(checks)
        for _, path, valid in checks:
            if not valid:
                self.flag(path, "Restaurar o destino ou corrigir o manifesto.")
        self.check("check_static_manifests")
        self.check("editorial_gate", "--check")
        # Algumas entregas preservam hashes além dos caminhos validados pelo registro.
        checked = 0
        for item in self.read("data/editorial/registry.json")["items"]:
            for asset in item.get("assetEvidence", []):
                name = asset.get("path", "")
                if not name.startswith(("blog-plantao/", "mensagens-que-importam/", "17_Portal_Vivo/capas/", "ecossistema/assets/previews/")):
                    continue
                target = (self.root / name).resolve()
                checked += 1
                if (not target.is_relative_to(self.root) or not target.is_file()
                        or hashlib.sha256(target.read_bytes()).hexdigest() != asset.get("sha256")):
                    self.flag(name, "Conferir o arquivo e a evidência SHA-256 no registro editorial antes de publicar.")
        self.summary["evidências dos blogs e capas 360X"] = checked

    def image(self, page, attrs, label, hashes, suffix, thumbnail=False):
        src = urlsplit(attrs.get("src") or "")
        path = (self.root / page).parent.joinpath(unquote(src.path)).resolve()
        if not thumbnail and not (attrs.get("alt") or "").strip():
            self.flag(label, "Descrever a ilustração no atributo alt.")
        if src.scheme or src.netloc or not path.is_relative_to(self.root) or path.suffix != suffix or not path.is_file():
            self.flag(label, f"Conferir o caminho local da capa {suffix}.")
            return
        budget = 80 if thumbnail else 350
        if path.stat().st_size > budget * 1024:
            self.flag(label, f"Revisar o peso da imagem acima de {budget} KiB.", "P3")
        data = path.read_bytes()
        if suffix == ".svg":
            try:
                validate_svg_file(path)
            except ValueError:
                self.flag(label, "Revisar SVG com o validador de imagens do projeto.")
                return
        else:
            if (len(data) < 30 or data[:4] != b"RIFF" or data[8:12] != b"WEBP"
                    or data[12:16] not in (b"VP8 ", b"VP8L", b"VP8X")
                    or int.from_bytes(data[4:8], "little") + 8 != len(data)):
                self.flag(label, "Gerar novamente o WebP truncado ou inválido.")
                return
            if not thumbnail and not all(re.fullmatch(r"[1-9][0-9]*", attrs.get(key) or "") for key in ("width", "height")):
                self.flag(label, "Declarar largura e altura para reservar espaço antes de carregar.", "P2")
        digest = hashlib.sha256(data).hexdigest()
        if digest in hashes:
            self.flag(label, f"Criar arte distinta da capa em {hashes[digest]}.", "P2")
        else:
            hashes[digest] = label

    def covers(self):
        self.check("build_blog_plantao", "--check")
        posts = self.read(BLOG)["posts"]
        seen, thumbnails = {}, {}
        if not posts:
            self.flag(BLOG, "Revisar o catálogo vazio.")
        for post in posts:
            page = post["url"]
            if not re.fullmatch(r"blog-plantao/[a-z0-9-]+/index\.html", page) or not (self.root / page).is_file():
                self.flag(BLOG, "Conferir rota de post e regenerar o blog.")
                continue
            images = self.document(page).covers
            if len(images) != 1:
                self.flag(page, "Usar exatamente uma img.post-cover.")
                continue
            self.image(page, images[0], page, seen, ".webp")
            self.image("index.html", {"src": post.get("thumbnail")}, page + " (miniatura)",
                       thumbnails, ".webp", thumbnail=True)
        self.summary["posts de plantão"] = len(posts)
        self.summary["capas distintas de plantão"] = len(seen)
        self.summary["miniaturas distintas de plantão"] = len(thumbnails)
        catalogs = self.document(MESSAGES).catalogs
        entries = json.loads(catalogs["dados-posts"])
        entries.pop("_fim", None)
        images = json.loads(catalogs.get("capas-estudos", "{}"))
        if not entries or set(entries) != set(images):
            self.flag(MESSAGES, "Conferir correspondência entre dados-posts e capas-estudos.")
        seen = {}
        for i, key in enumerate(entries, 1):
            if key in images:
                self.image(MESSAGES, images[key], f"{MESSAGES} #{i}", seen, ".svg")
        self.summary["estudos publicados"] = len(entries)
        self.summary["capas distintas dos estudos"] = len(seen)

        portal = "17_Portal_Vivo/index.html"
        banners = json.loads(self.document(portal).catalogs.get("capas-portal", "{}"))
        updates = {post["id"] for post in self.read("17_Portal_Vivo/data/posts.json")["posts"]}
        if not updates or updates != set(banners):
            self.flag(portal, "Conferir as ilustrações das atualizações em capas-portal.")
        seen = {}
        for key, name in banners.items():
            if not re.fullmatch(r"[a-z0-9-]+", name):
                self.flag(portal, "Revisar identificador da ilustração do Portal Vivo.")
                continue
            self.image(portal, {"src": f"capas/{name}.svg"}, key, seen, ".svg", thumbnail=True)
        self.summary["ilustrações distintas do Portal Vivo"] = len(seen)

    def network(self):
        self.check("build_360x_panel", "--check")
        projects = self.read(SITES)["projects"]
        urls = [site["url"] for site in projects]
        ids = {site["id"] for site in projects}
        self.summary["destinos 360X"] = len(projects)
        if not ids or len(projects) != len(ids) or len(set(urls)) != len(projects):
            self.flag(SITES, "Revisar diretório vazio, IDs ou URLs duplicados.")
        edges = self.read("ecossistema/data/mapa-conexoes.json")["connections"]
        self.summary["conexões 360X"] = len(edges)
        connected = set()
        pairs = set()
        for edge in edges:
            pair = frozenset((edge["source"], edge["target"]))
            if len(pair) != 2 or pair in pairs:
                self.flag("ecossistema/data/mapa-conexoes.json", "Revisar ligação com o próprio destino ou conexão duplicada.")
            pairs.add(pair)
            connected.update(pair)
            if not pair <= ids:
                self.flag("ecossistema/data/mapa-conexoes.json", "Corrigir conexão com destino ausente.")
        for project in sorted(ids - connected):
            self.flag(project, "Sugerir uma ligação temática para o destino isolado no mapa.", "P3")
        for name in ("index.html", "mapa.html", "painel.html"):
            page = "ecossistema/" + name
            links = {url for tag, url in self.document(page).refs if tag == "a"}
            for site in projects:
                if site["url"] not in links:
                    self.flag(page, f"Repor link acessível sem JavaScript para {site['id']}.")
        for site in projects:
            url = site["url"]
            parsed = urlsplit(url)
            if parsed.scheme != "https" or not parsed.hostname or parsed.username is not None:
                self.flag(site["id"], "Revisar endereço público HTTPS.")
            elif url.startswith(BASE):
                path = (self.root / unquote(parsed.path[len("/aldenirmed89/"):])).resolve()
                if path.is_dir():
                    path /= "index.html"
                if not path.is_relative_to(self.root) or not path.is_file():
                    self.flag(site["id"], "Corrigir rota interna no diretório.")
        if self.online:
            with ThreadPoolExecutor(max_workers=4) as pool:
                results = list(pool.map(probe, urls))
            self.summary["destinos com resposta direta"] = results.count("ok")
            for site, status in zip(projects, results):
                if status != "ok":
                    self.flag(site["id"], f"Conferir destino no navegador ({status}).", "P2")

    def accessibility(self):
        pages = set(self.read("data/site_manifest.json")["canonicalRoutes"].values())
        pages.update(x["url"] for x in self.read(BLOG)["posts"])
        pages.update([PANEL, MESSAGES, "blog-plantao/index.html"])
        pages = {path for path in pages if path.endswith(".html")}
        self.summary["páginas avaliadas"] = len(pages)
        for path in sorted(pages):
            target = (self.root / path).resolve()
            if not target.is_relative_to(self.root) or not target.is_file():
                self.flag(path, "Rever página ausente.")
                continue
            page = self.document(path)
            if not page.title or not page.has_lang or not page.viewport:
                self.flag(path, "Conferir título, idioma e viewport adaptável.")
            if page.images_missing_alt:
                self.flag(path, f"Definir alt em {page.images_missing_alt} imagem(ns).")
            if len(set(page.ids)) != len(page.ids):
                self.flag(path, "Eliminar IDs duplicados sem quebrar links internos.")

    def metrics(self):
        config = self.read("data/site-analytics.json")
        reports = self.read(DAILY)
        if not (config.get("enabled") is True and config.get("visitorCounterEnabled") is True
                and config.get("siteCode") == urlsplit(COUNTER).hostname.split(".")[0]
                and config.get("publicHost") == urlsplit(BASE).hostname
                and config.get("publicPathPrefix") == urlsplit(BASE).path):
            self.flag("data/site-analytics.json", "Conferir ativação e origem de estatísticas.", "P2")
        # O mesmo esquema de aceitação usado pela interface. Nunca imprimir o conteúdo do arquivo.
        rows = config["routes"]
        routes = "const rows = require('./data/site-analytics.json').routes; " \
                 f"if (require('{CORE}').routeList(rows).length !== rows.length) process.exit(1)"
        result = subprocess.run(["node", "-e", routes], cwd=self.root, capture_output=True, timeout=12)
        if not rows or result.returncode or any(not (self.root / row["path"]).is_file() for row in rows):
            self.flag("data/site-analytics.json", "Revisar a seleção de páginas, nomes e rotas repetidas ou inválidas.")
        self.summary["rotas configuradas no monitor"] = len(rows)
        if len(rows) > 30:
            self.flag("data/site-analytics.json", "Revisar o limite de 30 páginas no comparativo de seções.", "P2")
        self.summary["contador público"] = probe(COUNTER) if self.online else "não consultado"
        if self.online and self.summary["contador público"] != "ok":
            self.flag(PANEL, "Verificar a resposta do contador. Indisponibilidade não significa zero.", "P2")
        code = f"require('{CORE}').validate(require('./{DAILY}'))"
        if subprocess.run(["node", "-e", code], cwd=self.root, capture_output=True, timeout=12).returncode:
            self.flag(DAILY, "Validar esquema, totais e privacidade do relatório agregado.")
            return
        if reports["status"] == "ready":
            if not reports["days"]:
                self.flag(DAILY, "Corrigir estado pronto sem observações.")
            else:
                latest = max(day["date"] for day in reports["days"])
                age = (datetime.now(ZoneInfo(reports["source"]["timezone"])).date()
                       - datetime.fromisoformat(latest).date()).days
                if age < 0:
                    self.flag(DAILY, "Revisar observação com data futura.")
                elif age > 2:
                    self.flag(DAILY, "Conferir cobertura do arquivo, última observação há mais de dois dias.", "P2")
        self.summary["arquivo agregado diário"] = "disponível" if reports["status"] == "ready" else "indisponível"

    def run(self, selected, priority=None):
        for agent in selected:
            self.agent = agent
            try:
                AGENTS[agent](self)
            except (KeyError, IndexError, TypeError, ValueError, AttributeError, OSError, subprocess.SubprocessError) as exc:
                # Não enviar conteúdo de arquivos, campos inválidos ou mensagens externas ao relatório.
                self.flag(agent, f"Verificação incompleta ({type(exc).__name__}). Conferir entradas e dependências do agente.")
        self.findings.sort(key=lambda x: (x["priority"], x["agent"], x["target"]))
        counts = Counter(row["priority"] for row in self.findings)
        return {
            "checkedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "agents": list(selected),
            "online": self.online,
            "summary": self.summary,
            "totals": {key: counts[key] for key in LEVELS},
            "priorityFilter": priority,
            "findings": [row for row in self.findings if priority is None or row["priority"] == priority],
        }


AGENTS = {"rotas": Audit.routes, "capas": Audit.covers, "ecossistema": Audit.network,
          "acessibilidade": Audit.accessibility, "visitas": Audit.metrics}
LEVELS = ("P1", "P2", "P3")


def cell(value):
    # Caminhos vindos do catálogo não podem inserir HTML ou linhas extras no resumo de CI.
    return html.escape(re.sub(r"[\r\n|\x60\[\]]", " ", str(value)))


def markdown(report):
    total = report["totals"]
    lines = ["## AldenirMed 360X · auditoria contínua", "",
             f'{report["checkedAt"]} · {", ".join(report["agents"])}', "",
             f'**Falhas {total["P1"]}** · Revisões {total["P2"]} · Melhorias {total["P3"]}', "",
             "| Verificação | Resultado |", "|---|---|"]
    for label, value in report["summary"].items():
        lines.append(f"| {cell(label)} | {cell(value)} |")
    if report["priorityFilter"]:
        lines.append(f'\nFiltro {report["priorityFilter"]} aplicado às ações. Os totais incluem todas as prioridades.')
    if report["findings"]:
        lines.extend(["", "| Prioridade | Agente | Onde | Próxima ação |", "|---|---|---|---|"])
        for row in report["findings"]:
            lines.append("| {priority} | {agent} | `{target}` | {action} |".format(
                **{k: cell(v) for k, v in row.items()}))
    if "visitas" in report["agents"]:
        lines.extend(["", "O arquivo agregado e a resposta do contador são fontes distintas. "
                      "Uma resposta válida não confirma pessoas únicas ou cobertura histórica."])
    return "\n".join(lines)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--agent", action="append", choices=AGENTS, help="repetir para combinar agentes")
    cli.add_argument("--priority", choices=LEVELS, help="filtrar ações, mantendo os totais e o código de saída")
    cli.add_argument("--online", action="store_true", help="conferir destinos públicos e contador")
    cli.add_argument("--json", action="store_true", help="emitir JSON em vez de Markdown")
    args = cli.parse_args()
    report = Audit(online=args.online).run(dict.fromkeys(args.agent or AGENTS), args.priority)
    print(json.dumps(report, ensure_ascii=False, indent=2) if args.json else markdown(report))
    return int(report["totals"]["P1"] > 0)


if __name__ == "__main__":
    sys.exit(main())
