#!/usr/bin/env python3
"""IndexNow para o artefato público AldenirMed89, sem ler conteúdo clínico.

O comando prepare gera exclusivamente o arquivo público de verificação.
O comando plan imprime um output do GitHub Actions sem fazer rede; no primeiro
deploy com esta integração, inclui o sitemap público completo; nos seguintes,
somente rotas canônicas cujo próprio HTML mudou. O job deploy verifica a chave
já publicada e notifica a API oficial. Nunca há envio em PR ou em testes.

A chave abaixo foi gerada para a prova pública de propriedade IndexNow, não é
credencial privada e não dá acesso à conta, repositório ou dados.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote, urlsplit

HOST = "aldenirfilho.github.io"
PROJECT_PREFIX = "/aldenirmed89/"
BASE_URL = "https://" + HOST + PROJECT_PREFIX
KEY = "8b66ed0ebd7249c799166f8aed955764"
KEY_FILENAME = KEY + ".txt"
KEY_LOCATION = BASE_URL + KEY_FILENAME
SCRIPT_PATH = "scripts_admin/indexnow.py"
SITEMAP_NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
MAX_SITEMAP_URLS = 10_000
COMMIT_SHA = re.compile(r"^[0-9a-f]{40}$")


def public_html_path(url: str) -> str:
    """Resolve somente uma URL HTTPS, sem query, para HTML do projeto."""
    if not url or any(ord(ch) <= 32 or ord(ch) >= 127 for ch in url):
        raise ValueError("URL vazia ou sem codificação segura.")
    parts = urlsplit(url)
    if (
        parts.scheme != "https"
        or parts.netloc != HOST
        or not parts.path.startswith(PROJECT_PREFIX)
        or parts.query
        or parts.fragment
        or "?" in url
        or "#" in url
        or re.search(r"%(?![0-9a-fA-F]{2})|%2f|%5c", parts.path, re.I)
    ):
        raise ValueError("URL fora do prefixo HTTPS público permitido.")
    path = unquote(parts.path, errors="strict")
    if (
        not path.startswith(PROJECT_PREFIX)
        or any(ch in path for ch in ("\\", "%", "?", "#", "//"))
        or any(ord(ch) < 32 or ord(ch) == 127 for ch in path)
        or any(segment in (".", "..") for segment in path.split("/"))
    ):
        raise ValueError("Caminho de URL ambíguo ou não permitido.")
    relative = path[len(PROJECT_PREFIX):]
    if not relative or relative.endswith("/"):
        relative += "index.html"
    if not relative.endswith(".html"):
        raise ValueError("Sitemap contém uma rota que não é HTML canônico.")
    # Defensa em profundidade: o gerador já exclui rotas privadas, mas esta
    # etapa é fail-closed se um futuro sitemap malformado as introduzir.
    private = {"_private", "private", "inbox", "juridico-financeiro"}
    if any(x.startswith(".") or x.casefold() in private for x in relative.split("/")):
        raise ValueError("Caminho não público no sitemap.")
    return relative


def public_sitemap_urls(site: Path) -> dict[str, str]:
    """URL -> caminho de HTML existente, proveniente do sitemap allowlisted."""
    root = ET.parse(site / "sitemap.xml").getroot()
    if root.tag != f"{{{SITEMAP_NS}}}urlset":
        raise ValueError("Esperado sitemap XML urlset público.")
    urls: dict[str, str] = {}
    for node in root:
        if node.tag != f"{{{SITEMAP_NS}}}url":
            raise ValueError("Elemento não reconhecido no sitemap.")
        locs = node.findall(f"{{{SITEMAP_NS}}}loc")
        if len(locs) != 1 or locs[0].text is None:
            raise ValueError("O sitemap deve conter um loc por rota.")
        url = locs[0].text
        relative = public_html_path(url)
        target = site / relative
        if (
            url in urls
            or not target.is_file()
            or target.is_symlink()
            or not target.resolve().is_relative_to(site.resolve())
        ):
            raise ValueError("Sitemap duplicado ou rota fora do artefato público.")
        urls[url] = relative
        if len(urls) > MAX_SITEMAP_URLS:
            raise ValueError("Sitemap excede o limite por requisição IndexNow.")
    if BASE_URL not in urls:
        raise ValueError("Homepage canônica ausente do sitemap.")
    return urls


def prepare(site: Path) -> Path:
    public_sitemap_urls(site)
    key_file = site / KEY_FILENAME
    if key_file.is_symlink() or (
        key_file.exists() and key_file.read_text(encoding="utf-8") != KEY
    ):
        raise ValueError("Arquivo de prova público existente não corresponde à chave.")
    key_file.write_text(KEY, encoding="utf-8")
    return key_file


def make_payload(
    site: Path, *, initial: bool, changed_paths: set[str] | None = None
) -> dict[str, object] | None:
    urls = public_sitemap_urls(site)
    key_file = site / KEY_FILENAME
    if key_file.is_symlink() or key_file.read_text(encoding="utf-8") != KEY:
        raise ValueError("Arquivo de prova ausente, alterado ou não seguro.")
    selected = sorted(
        url for url, filename in urls.items()
        if initial or filename in (changed_paths or set())
    )
    if not selected:
        return None
    return {"host": HOST, "key": KEY, "keyLocation": KEY_LOCATION, "urlList": selected}


def git_plan(before: str, after: str) -> tuple[bool, set[str]]:
    """Identifica a introdução do script e HTMLs modificados no push."""
    if not COMMIT_SHA.fullmatch(before) or not COMMIT_SHA.fullmatch(after):
        raise ValueError("SHA de antes/depois inválido; não há envio.")
    if before == "0" * 40:
        raise ValueError("Sem commit anterior não há envio automático.")
    for sha in (before, after):
        subprocess.run(
            ["git", "cat-file", "-e", f"{sha}^{{commit}}"], check=True,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
    previous_script = subprocess.run(
        ["git", "cat-file", "-e", f"{before}:{SCRIPT_PATH}"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    changed = subprocess.check_output(
        ["git", "diff", "--name-only", "--diff-filter=ACMR", "-z", before, after, "--"]
    ).decode("utf-8").split("\0")
    changed_paths = set(filter(None, changed))
    # Só realiza o primeiro envio quando esta integração efetivamente foi
    # introduzida no push, não quando um push tem o histórico incompleto.
    initial = previous_script.returncode != 0 and SCRIPT_PATH in changed_paths
    return initial, changed_paths


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    prepare_parser = sub.add_parser("prepare", help="gera chave no artefato público")
    prepare_parser.add_argument("site", type=Path)
    plan_parser = sub.add_parser("plan", help="gera payload compacto; não notifica a API")
    plan_parser.add_argument("site", type=Path)
    plan_parser.add_argument("--before", required=True)
    plan_parser.add_argument("--after", required=True)
    args = parser.parse_args()
    if args.command == "prepare":
        prepare(args.site)
    else:
        initial, changed_paths = git_plan(args.before, args.after)
        payload = make_payload(args.site, initial=initial, changed_paths=changed_paths)
        print("payload=" + (json.dumps(payload, separators=(",", ":")) if payload else ""))


if __name__ == "__main__":
    main()
