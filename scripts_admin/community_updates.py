#!/usr/bin/env python3
"""Feeds públicos e resumo diário de conteúdos incorporados à versão principal.

O build chama build_updates(root, site). A execução manual no GitHub só exibe
a prévia. A edição agendada usa o tag de cada boletim como marco do próximo.
O GitHub controla os canais e os destinatários das notificações de Releases.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from hashlib import sha256
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.request import urlopen
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo

REPO = "aldenirfilho/aldenirmed89"
BASE = "https://aldenirfilho.github.io/aldenirmed89/"
CENTER = "18_Centro_Tripulacao/"
FEEDS = CENTER + "feeds/"
WORKFLOW = ".github/workflows/boletim-360x.yml"
TAG = "boletim-360x-"
SECTIONS = {
    "blog": "Blog de Plantão", "radar": "Radar Científico", "clinica": "Clínica e UTI",
    "temi": "Estudo e TEMI", "biblioteca": "Biblioteca IA",
    "ferramentas": "Calculadoras e ferramentas", "comunidade": "Comunidade e 360X",
}
# Um leitor pode rejeitar um feed sem entradas. A apresentação do canal é
# estável, distinta das notícias e não entra no resumo agendado.
LANDING = {
    "blog": "blog-plantao/index.html", "radar": "15_Radar_Cientifico/index.html",
    "clinica": "index.html#modulos", "temi": "questoes/index.html",
    "biblioteca": "02_Biblioteca_IA_Engine/index.html", "ferramentas": "03_Calculadoras_E_Apps/index.html",
}
BLOG_TOPICS = {
    "Terapia nutricional", "Gastroenterologia crítica", "Infectologia crítica",
    "Hematologia crítica e hemoterapia", "Clínica médica", "Semiologia neurológica",
    "Infectologia e neurologia", "Via aérea e sedoanalgesia", "Via aérea",
    "Hemodinâmica", "Ventilação mecânica", "Neurointensivismo", "Trabalho e educação médica",
}
# Rótulos editoriais curtos, sem copiar o texto dos posts para os avisos.
BLOG_LABELS = {"ia-e-a-primeira-vaga": "IA, primeira vaga e formação médica"}
# Não replicar textos livres, nomes de arquivos de acervo, mensagens de commit
# ou instruções clínicas no feed, nas notificações ou em notas de publicação.
SOURCES = {
    "15_Radar_Cientifico/data/radar.js": ("radar", "Radar Científico", "15_Radar_Cientifico"),
    "jornal-360/data/edicoes.json": ("radar", "Jornal Diário 360", "jornal-360"),
    "02_Biblioteca_IA_Engine/data/biblioteca_publication_baseline.json":
        ("biblioteca", "Biblioteca IA", "02_Biblioteca_IA_Engine"),
    "17_Portal_Vivo/data/posts.json": ("comunidade", "Portal Vivo", "17_Portal_Vivo"),
    "creditos-autor/data/axiomas.json": ("comunidade", "Créditos do Autor", "creditos-autor"),
    "ecossistema/data/sites-360x.json": ("comunidade", "Mapa do Complexo 360X", "ecossistema"),
    "mensagens-que-importam/index.html": ("comunidade", "Mensagens que Importam", "mensagens-que-importam"),
    "03_Calculadoras_E_Apps/index.html": ("ferramentas", "Calculadoras e apps", "03_Calculadoras_E_Apps"),
    "13_RenalDose_Antimicrobianos/index.html": ("ferramentas", "RenalDose ICU", "13_RenalDose_Antimicrobianos"),
    "14_SAPS3_Calculator/index.html": ("ferramentas", "SAPS 3", "14_SAPS3_Calculator"),
}
CLINICAL = {
    "Hematologia_Critica": "Hematologia", "Reumatologia_Critica": "Reumatologia",
    "Infectologia_Critica": "Infectologia", "Pneumologia_Critica": "Pneumologia",
    "Dermatologia_Critica": "Dermatologia", "Sindrome_Coronariana_Aguda": "Síndrome coronariana aguda",
    "Emergencias_Cardiopulmonares": "Emergências cardiopulmonares", "Almanaque_ECG": "Almanaque ECG",
    "Delirium_UTI": "Delirium na UTI", "TCE_Grave_CRASH": "Traumatismo craniano",
    "Semiologia_Neurologica_Topografica": "Semiologia neurológica",
    "Sepse_Choque_Septico": "Sepse e choque", "Hepatite_Alcool_Associada": "Hepatite associada ao álcool",
    "AVC_Turbo_TEMI": "AVC Turbo TEMI", "Bacterias_Super_Resistentes": "Resistência bacteriana",
    "RCP_Turbo_TEMI": "RCP Turbo TEMI", "Doencas_Geneticas": "Doenças genéticas",
    "Ventilacao_Mecanica/respirasense": "Ventilação mecânica",
}


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.PIPE).decode("utf-8")


def iso(epoch):
    return datetime.fromtimestamp(int(epoch), timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class Visible(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.ignore = False
        self.words = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        if tag in ("style", "script"):
            self.ignore = not (tag == "script" and dict(attrs).get("type") == "application/json")

    def handle_endtag(self, tag):
        if tag in ("style", "script"):
            self.ignore = False

    def handle_data(self, data):
        if not self.ignore:
            self.words.extend(data.split())


def changed(root, rev, path):
    before = git(root, "show", f"{rev}^1:{path}")
    after = git(root, "show", f"{rev}:{path}")
    if path.endswith(".html"):
        return Visible(before).words != Visible(after).words
    if path.endswith(".json"):
        def content(raw):
            data = json.loads(raw)
            if isinstance(data, dict):
                if path.endswith("biblioteca_publication_baseline.json"):
                    return data.get("corpusFingerprint")
                for field in ("updatedAt", "generatedAt", "lastScanAt", "atualizadoEm"):
                    data.pop(field, None)
            return data
        return content(before) != content(after)
    if path.endswith(".js"):
        # Correções de espaçamento, datas de revisão e comentários isolados.
        def material(text):
            return [line.strip() for line in text.splitlines() if line.strip() and not re.match(
                r'^\s*(?://|"(?:generatedAt|lastScanAt|checkedAt|lastUpdatedAt|updatedAt)"\s*:)', line)]
        return material(before) != material(after)
    return before.strip() != after.strip()


def target(path):
    if path in SOURCES:
        return SOURCES[path]
    if re.fullmatch(r"questoes/data/qbank_[a-z0-9_]+\.js", path):
        return "temi", "Banco de questões TEMI", "questoes"
    if re.fullmatch(r"(10_DESAFIOS|11_MNEMONICOS)/catalogo_[a-z0-9_]+\.json", path):
        return ("temi", "Desafios", "desafios") if path.startswith("10_") else ("temi", "Mnemônicos", "mnemonicos")
    if re.fullmatch(r"24_Semiologia/(?:Cardiovascular/|Abdominal/|Atlas/)?(?:index\.html|data/[a-z0-9_-]+\.(?:js|json))", path):
        return "clinica", "Semiologia", "24_Semiologia"
    for module, label in CLINICAL.items():
        folder = "01_Modulos_Clinicos/" + module
        if path.startswith(folder + "/") and re.fullmatch(
            r"(?:resistencia-antimicrobianos/)?(?:[a-z0-9_-]+\.html|data/[a-z0-9_-]+\.(?:js|json)|assets/data\.js)",
            path[len(folder) + 1:]
        ):
            return "clinica", label, folder
    return None


def notice(rev, stamp, section, title, route):
    key = sha256((rev + ":" + section + ":" + route).encode()).hexdigest()
    return {"id": key, "section": section, "title": title, "url": BASE + route, "publishedAt": stamp}


def blog_routes(site):
    path = site / "blog-plantao/data/posts.json"
    if not path.is_file():
        return {}
    result = {}
    for row in json.loads(path.read_text(encoding="utf-8"))["posts"]:
        slug = row.get("slug", "")
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
            continue
        source = row.get("source", "")
        if re.fullmatch(r"25_Blog_Plantao/posts/\d{4}-\d{2}-\d{2}-\d{4}-" + slug + r"\.md", source):
            topic = row.get("tema")
            label = topic if isinstance(topic, str) and topic in BLOG_TOPICS else "Blog de Plantão"
            result[source] = ("blog-plantao/" + slug + "/index.html", BLOG_LABELS.get(slug, label))
    return result


def revisions(root):
    # A criação do workflow é o marco inicial. Não notificar o acervo histórico.
    try:
        revision, stamp = git(root, "log", "-1", "--format=%H %ct").split()
        start = git(root, "log", "-1", "--first-parent", "--diff-filter=A", "--format=%H", "--", WORKFLOW).strip()
    except (OSError, subprocess.CalledProcessError):
        return "local", iso(datetime.now(timezone.utc).timestamp()), []
    if not start:
        return revision, iso(stamp), []
    history = git(root, "-c", "core.quotePath=false", "log", "--first-parent", "--format=@@%H %ct",
                  "--no-renames", "--name-status", "--diff-filter=AM", start + "..HEAD", "--")
    changes = []
    for block in re.split(r"(?m)^@@", history)[1:]:
        line, *paths = block.splitlines()
        sha, epoch = line.split()
        changes.append((sha, iso(epoch), [p.split("\t", 1) for p in paths if p]))
    changes.append((start, iso(git(root, "log", "-1", "--format=%ct", start)), []))
    return revision, iso(stamp), changes


def feed(root, site, since=None):
    revision, generated, history = revisions(root)
    posts = blog_routes(site)
    items = []
    if since and since not in {row[0] for row in history}:
        raise ValueError("A última edição não pertence ao histórico do canal.")
    for rev, stamp, changes in history[:-1]:
        if rev == since:
            break
        batch = {}
        for mode, path in changes:
            if path in posts:
                section = "blog"
                route, label = posts[path]
            else:
                destination = target(path)
                if not destination:
                    continue
                section, label, folder = destination
                route = folder + "/index.html"
            if not (site / route).is_file() or (mode == "M" and not changed(root, rev, path)):
                continue
            title = label + " · conteúdo atualizado"
            if section == "blog":
                title = ("Novo artigo · " if mode == "A" else "Artigo atualizado · ") + label
            batch[route] = notice(rev, stamp, section, title, route)
        items.extend(batch.values())
        if len(items) >= 100:
            break
    # A abertura do canal só aparece no site e no Atom. Não dispara e-mails.
    if since is None:
        first, stamp, _ = history[-1] if history else (revision, generated, [])
        items.append(notice(first, stamp, "comunidade", "Associação gratuita e avisos por seção",
                            CENTER + "index.html#associacao"))
    items = items[:100]
    return {"schemaVersion": 1, "revision": revision, "generatedAt": generated, "totalFiles": len(items),
            "sections": [{"id": key, "label": value} for key, value in SECTIONS.items()], "items": items}


def atom(data, key, label, welcome=None):
    doc = ET.Element("feed", xmlns="http://www.w3.org/2005/Atom")
    url = BASE + FEEDS + key + ".xml"
    entries = [i for i in data["items"] if key == "todos" or i["section"] == key]
    if welcome:
        entries.append(welcome)
    ET.SubElement(doc, "id").text = url
    ET.SubElement(doc, "title").text = "AldenirMed 360X · " + label
    ET.SubElement(doc, "updated").text = max((row["publishedAt"] for row in entries), default=data["generatedAt"])
    ET.SubElement(ET.SubElement(doc, "author"), "name").text = "AldenirMed 360X"
    ET.SubElement(doc, "link", rel="self", href=url, type="application/atom+xml")
    ET.SubElement(doc, "link", rel="alternate", href=BASE + CENTER + "#associacao")
    for row in entries:
        entry = ET.SubElement(doc, "entry")
        ET.SubElement(entry, "id").text = "urn:sha256:" + row["id"]
        ET.SubElement(entry, "title").text = row["title"]
        ET.SubElement(entry, "updated").text = row["publishedAt"]
        ET.SubElement(entry, "link", href=row["url"])
        ET.SubElement(entry, "category", term=row["section"], label=SECTIONS[row["section"]])
    return ET.tostring(doc, encoding="utf-8", xml_declaration=True)


def build_updates(root: Path, site: Path):
    folder = site / FEEDS
    folder.mkdir(parents=True, exist_ok=True)
    data = feed(root, site)
    for key, label in {"todos": "Todas as seções", **SECTIONS}.items():
        welcome = None
        if key in LANDING:
            route = LANDING[key]
            initial = next((row for row in data["items"] if row["url"].endswith("#associacao")), None)
            if initial and (site / route.split("#")[0]).is_file():
                welcome = notice(initial["id"], initial["publishedAt"], key, "Conheça o canal · " + label, route)
        (folder / (key + ".xml")).write_bytes(atom(data, key, label, welcome))
    (folder / "atualizacoes.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return data


def api(path, payload=None):
    args = ["gh", "api", "repos/" + REPO + "/" + path]
    if payload is not None:
        args += ["--method", "POST", "--input", "-"]
    result = subprocess.run(args, input=json.dumps(payload) if payload is not None else None,
                            capture_output=True, text=True, check=True)
    return json.loads(result.stdout)


def fetch_public(url):
    if not url.startswith(BASE):
        raise ValueError("Endereço fora do portal.")
    with urlopen(url, timeout=20) as response:
        if response.status != 200 or not response.geturl().startswith(BASE):
            raise ValueError("O destino não está disponível no portal.")
        return response.read(250_000)


def bulletin(rows, day, revision):
    lines = ["Novidades disponíveis no AldenirMed 360X.", ""]
    # Repetições de um destino desde a última edição são agrupadas.
    for section, label in SECTIONS.items():
        by_url = {}
        for row in rows:
            if row["section"] == section:
                by_url.setdefault(row["url"], row["title"])
        if by_url:
            lines += ["### " + label, ""]
            for number, (url, title) in enumerate(by_url.items(), 1):
                suffix = f" · {number}" if len(by_url) > 1 and section == "blog" else ""
                lines.append(f"- [{title}{suffix}]({url})")
            lines.append("")
    lines += ["Materiais educativos sujeitos a revisão médica.",
              f"[Acompanhar por seção ou cancelar avisos]({BASE}{CENTER}#associacao)"]
    return {"tag_name": TAG + day.isoformat(), "target_commitish": revision,
            "name": "AldenirMed 360X · " + day.strftime("%d/%m/%Y"), "body": "\n".join(lines),
            "draft": False, "prerelease": False, "make_latest": "false", "generate_release_notes": False}


def run(root, publish=False):
    revision = git(root, "rev-parse", "HEAD").strip()
    if publish and not (os.getenv("GITHUB_REPOSITORY") == REPO and os.getenv("GITHUB_REF") == "refs/heads/main"
                        and os.getenv("GITHUB_SHA") == revision and os.getenv("GITHUB_EVENT_NAME") == "schedule"):
        raise ValueError("A publicação exige a execução agendada da versão principal.")
    day = datetime.now(ZoneInfo("America/Fortaleza")).date()
    tags = git(root, "tag", "--list", TAG + "*").splitlines()
    editions = sorted(tag for tag in tags if re.fullmatch(TAG + r"\d{4}-\d{2}-\d{2}", tag))
    if editions and editions[-1] >= TAG + day.isoformat():
        print("A edição de hoje já existe.")
        return
    # checkout com histórico completo. Os tags persistem entre execuções.
    history = revisions(root)[2]
    if not history:
        raise ValueError("O histórico do canal não está disponível.")
    since = git(root, "rev-list", "-n", "1", editions[-1]).strip() if editions else history[-1][0]
    pending = feed(root, root, since)["items"]
    if not pending:
        print("Sem mudanças editoriais desde a última edição.")
        return
    # Só a execução de deploy em main, com o mesmo conteúdo acessível no Pages,
    # habilita uma edição. O boletim em si nunca é usado como fonte de conteúdo.
    runs = api("actions/workflows/deploy-seguro.yml/runs?branch=main&event=push&status=success&head_sha=" + revision)
    if not any(run["head_sha"] == revision and run["conclusion"] == "success" and run["event"] == "push"
               and run["head_branch"] == "main" for run in runs["workflow_runs"]):
        raise ValueError("A publicação desta versão ainda não foi confirmada pelo GitHub.")
    live = json.loads(fetch_public(BASE + FEEDS + "atualizacoes.json?rev=" + revision))
    if live["revision"] != revision or live["items"] != feed(root, root)["items"]:
        raise ValueError("O arquivo público ainda não corresponde à versão verificada.")
    for url in sorted({row["url"] for row in pending}):
        if b"<html" not in fetch_public(url).lower():
            raise ValueError("Uma das páginas da edição não abriu.")
    payload = bulletin(pending, day, revision)
    if not publish:
        print("Simulação. Nenhum boletim publicado.\n" + payload["body"])
        return
    result = api("releases", payload)
    if result["tag_name"] != payload["tag_name"] or result["draft"]:
        raise ValueError("O GitHub não confirmou o boletim.")
    print("Edição publicada no GitHub · " + payload["tag_name"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publicar", action="store_true")
    run(Path(__file__).resolve().parents[1], parser.parse_args().publicar)
