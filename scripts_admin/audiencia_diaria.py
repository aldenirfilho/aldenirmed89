#!/usr/bin/env python3
"""Audiência pública diária do AldenirMed, só com os contadores agregados.

Sem argumentos consulta ontem em UTC e escreve JSON em stdout. A tarefa no
GitHub publica o mesmo contrato no ramo exclusivo de relatórios. Não baixa
exportações individuais nem precisa de acesso à conta do GoatCounter.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
REPO = "aldenirfilho/aldenirmed89"
BRANCH = "audiencia-diaria"
COUNTER = "aldenirrochadeoliveirafilho1989"
PREFIX = "/aldenirmed89/"
EVENT = "am360x-navegador-dia-v1"
INSTALL = date(2026, 12, 20)
BLOG = "blog-plantao/index.html"
MAX = 2**53 - 1


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def number(value):
    if type(value) is str and re.fullmatch(r"[0-9]+|[0-9]{1,3}([., \u00a0\u202f])[0-9]{3}(?:\1[0-9]{3})*", value.strip()):
        value = int(re.sub(r"[^0-9]", "", value))
    if type(value) is not int or not 0 <= value <= MAX:
        raise ValueError("Contagem inválida na fonte pública.")
    return value


def catalog(root=ROOT):
    config = json.loads((root / "data/site-analytics.json").read_text(encoding="utf-8"))
    if not (config["enabled"] is True and config["visitorCounterEnabled"] is True
            and config["siteCode"] == COUNTER and config["publicPathPrefix"] == PREFIX
            and config["publicHost"] == "aldenirfilho.github.io"):
        raise ValueError("Monitor desativado ou origem alterada.")
    routes = {}
    for row in config["routes"] + config.get("dailyRoutes", []):
        path, label = row["path"], row["label"]
        if not re.fullmatch(r"(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+\.html", path) or path in routes:
            raise ValueError("Rota repetida ou inválida.")
        if not re.fullmatch(r"[\w À-ÿ()&,./+-]{1,100}", label):
            raise ValueError("Rótulo inválido.")
        routes[path] = (path, label)
    # O fechamento roda no GitHub. As páginas complementares não geram
    # consultas ao contador para cada pessoa que abre o site.
    sections = dict(routes)
    for parent, pages in config.get("dailyGroups", {}).items():
        if parent not in sections or not isinstance(pages, list):
            raise ValueError("Seção de audiência diária inválida.")
        for path in pages:
            if not re.fullmatch(r"(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+\.html", path) or path in routes:
                raise ValueError("Página agrupada repetida ou inválida.")
            routes[path] = sections[parent]
    blog = json.loads((root / "blog-plantao/data/posts.json").read_text(encoding="utf-8"))
    for post in blog["posts"]:
        path = post["url"]
        if not re.fullmatch(r"blog-plantao/[a-z0-9-]+/index\.html", path) or path in routes:
            raise ValueError("Post repetido ou inválido.")
        routes[path] = routes[BLOG]
    return routes


class Counter:
    def __init__(self):
        self.next_read = 0
        self.opener = build_opener(NoRedirect)

    def __call__(self, path, start, end):
        url = f"https://{COUNTER}.goatcounter.com/counter/{quote(path, safe='')}.json?start={start}&end={end}"
        for attempt in range(3):
            time.sleep(max(0, self.next_read - time.monotonic()))
            self.next_read = time.monotonic() + 0.33
            try:
                try:
                    response = self.opener.open(Request(url, headers={"Accept": "application/json"}), timeout=10)
                except HTTPError as error:
                    if error.code != 404:
                        raise
                    response = error
                with response:
                    if response.status not in (200, 404):
                        raise ValueError("Resposta inesperada do contador.")
                    data = json.loads(response.read(4096))
                    count = number(data["count"])
                    if response.status == 404:
                        if count != 0 or number(data["count_unique"]) != 0:
                            raise ValueError("Resposta 404 não reconhecida.")
                        return None
                    return count
            except (URLError, TimeoutError, ConnectionError) as error:
                if attempt == 2 or isinstance(error, HTTPError) and error.code < 500 and error.code != 429:
                    raise RuntimeError("Contador temporariamente indisponível.") from None
                time.sleep(5 * (attempt + 1))


def day_count(read, day, path):
    """A hora 00 do dia seguinte está incluída no intervalo da fonte."""
    end = day + timedelta(days=1)
    span = read(path, day, end)
    if span is None:
        return None
    # Só uma resposta explícita de ausência na hora de fronteira vale como
    # zero a descontar. Falhas de rede, de acesso e de formato interrompem o job.
    boundary = read(path, end, end)
    if boundary is not None and boundary > span:
        raise ValueError("Contagens inconsistentes na mudança do dia UTC.")
    return span - (boundary or 0)


def report(day, read, routes):
    total = day_count(read, day, "TOTAL")
    event = day_count(read, day, EVENT) if day >= INSTALL else None
    if total is None or (event is not None and event > total):
        raise ValueError("Total indisponível ou incompatível com o evento diário.")
    # Não exibir como alcance diário o dia da implantação, um período sem
    # evento ou um intervalo com registros apenas na hora de fronteira.
    visitors = event if day > INSTALL and event else None
    visits = total - (event or 0)
    totals = {}
    observed = 0
    for path, destination in routes.items():
        full = PREFIX + path
        canonical = re.sub(r"(^|/)index\.html$", r"\1", full)
        count = day_count(read, day, canonical)
        if not count and canonical != full:
            count = day_count(read, day, full)
        if count is None or count == 0:
            continue
        observed += 1
        totals[destination] = totals.get(destination, 0) + count
    if sum(totals.values()) > visits:
        raise ValueError("A soma das seções supera as visitas. Repetir após a atualização da fonte.")
    sections = [{"path": path, "label": label, "visits": count}
                for (path, label), count in totals.items()]
    return {
        "schemaVersion": 1, "date": day.isoformat(),
        "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "visitors": visitors, "visits": visits,
        "coverage": {"observed": observed, "monitored": len(routes)},
        "sections": sorted(sections, key=lambda row: (-row["visits"], row["label"])),
    }


def summary(data):
    visitors, coverage = data["visitors"], data["coverage"]
    text = [
        f"## AldenirMed 360X · {data['date']} UTC", "",
        f"- Visitantes estimados por navegador · **{visitors if visitors is not None else 'indisponível'}**",
        f"- Visitas registradas · **{data['visits']}**",
        f"- Páginas com registro · {coverage['observed']} de {coverage['monitored']} monitoradas",
        "", "| Seção | Visitas |", "|---|---:|",
        *[f"| {row['label']} | {row['visits']} |" for row in data["sections"]],
        "", "O ranking reúne as páginas monitoradas por seção, incluindo artigos do blog e edições do jornal.",
        "Uma pessoa pode usar vários navegadores. Um navegador pode ser compartilhado.",
        "A contagem por navegador começa com o primeiro dia completo em 21/12/2026 UTC.",
        "A ausência do evento não estabelece zero visitantes. A fonte pode ter atraso de até quatro horas.",
        "", "[Abrir o painel](https://aldenirfilho.github.io/aldenirmed89/18_Centro_Tripulacao/painel-visitas.html)",
    ]
    return "\n".join(text) + "\n"


def github(route, payload=None, *, method=None):
    # Este token efêmero só é enviado à API do repositório, nunca à fonte de dados.
    request = Request(f"https://api.github.com/repos/{REPO}/git/{route}",
                      headers={"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
                               "Accept": "application/vnd.github+json", "Content-Type": "application/json"},
                      data=None if payload is None else json.dumps(payload).encode(), method=method)
    try:
        with build_opener(NoRedirect).open(request, timeout=20) as response:
            return json.load(response)
    except HTTPError as error:
        if error.code == 404 and route == "ref/heads/" + BRANCH and payload is None:
            return None
        raise


def scheduled_days(today, api=github):
    """Se ontem ainda faltar, coletar também até duas lacunas dos últimos 30 dias."""
    previous = api("ref/heads/" + BRANCH)
    history = set()
    if previous:
        tree = api("commits/" + previous["object"]["sha"])["tree"]["sha"]
        listing = api("trees/" + tree)
        if listing.get("truncated"):
            raise ValueError("Histórico incompleto.")
        history = {entry["path"] for entry in listing["tree"] if entry["type"] == "blob"}
    yesterday = today - timedelta(days=1)
    if yesterday.isoformat() + ".json" in history:
        return []
    days = [yesterday]
    for offset in range(2, 31):
        day = today - timedelta(days=offset)
        if day < INSTALL - timedelta(days=1) or len(days) == 3:
            break
        if day.isoformat() + ".json" not in history:
            days.append(day)
    return days


def save(reports, api=github):
    """Um commit somente de agregados. O primeiro não tem pai nem árvore base."""
    ref = "heads/" + BRANCH
    prev = api("ref/" + ref)
    parent = prev["object"]["sha"] if prev else None
    changes = []
    for data in reports:
        day = date.fromisoformat(data["date"]).isoformat()
        changes.append({"path": day + ".json", "mode": "100644", "type": "blob",
                        "content": json.dumps(data, ensure_ascii=False, indent=2) + "\n"})
    tree = {"tree": changes}
    if parent:
        tree["base_tree"] = api("commits/" + parent)["tree"]["sha"]
    sha = api("trees", tree)["sha"]
    commit = api("commits", {"message": "Audiência diária até " + reports[0]["date"],
                             "tree": sha, "parents": [parent] if parent else []})
    if parent:
        api("refs/" + ref, {"sha": commit["sha"], "force": False}, method="PATCH")
    else:
        api("refs", {"ref": "refs/" + ref, "sha": commit["sha"]})
    if api("ref/" + ref)["object"]["sha"] != commit["sha"]:
        raise RuntimeError("Não foi possível confirmar a gravação do relatório.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publish", action="store_true")
    parser.add_argument("--days", type=int, default=1, choices=range(1, 31))
    args = parser.parse_args()
    if args.publish and not (os.getenv("GITHUB_REPOSITORY") == REPO and os.getenv("GITHUB_REF") == "refs/heads/main"
                             and os.getenv("GITHUB_EVENT_NAME") in ("schedule", "workflow_dispatch")
                             and os.getenv("GITHUB_TOKEN")):
        raise RuntimeError("Publicação exclusiva do agendamento ou fluxo manual na versão principal.")
    today = datetime.now(timezone.utc).date()
    if args.publish and os.environ["GITHUB_EVENT_NAME"] == "schedule":
        days = scheduled_days(today)
        if not days:
            with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as stream:
                stream.write(f"Fechamento de {today - timedelta(days=1)} UTC já publicado. Nenhuma nova coleta.\n")
            return
    else:
        days = [today - timedelta(days=n) for n in range(1, args.days + 1)]
    routes, read = catalog(), Counter()
    data = [report(day, read, routes) for day in days]
    if args.publish:
        save(data)
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as stream:
            stream.write(summary(data[0]))
            stream.write(f"\nDias atualizados no histórico · {len(data)}\n")
    else:
        print(json.dumps(data[0] if len(data) == 1 else data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (KeyError, TypeError, ValueError, RuntimeError, OSError):
        message = "Não foi possível confirmar a coleta e a gravação dos dados. Confira o histórico e repita a execução."
        print(message, file=sys.stderr)
        if os.environ.get("GITHUB_STEP_SUMMARY"):
            with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as stream:
                stream.write(message + "\n")
        sys.exit(1)
