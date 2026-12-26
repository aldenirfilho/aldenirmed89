#!/usr/bin/env python3
"""Gera a página ``canal/index.html``: aulas do canal no YouTube com apostila e slides.

Fonte única: ``canal/data/aulas.json``. Para publicar uma aula nova:

  1. Envie ``<slug>-apostila.pdf`` e ``<slug>-slides.pdf`` para a pasta pública do
     Google Drive (``canal.pastaDrive``) e copie a capa para ``canal/capas/<slug>.webp``
     (640x360). Os PDFs novos não entram no repositório, que tem limite de tamanho.
  2. Acrescente a aula em ``canal/data/aulas.json`` com o campo ``drive``:
     ``{"apostila": {"id": "...", "bytes": 0}, "slides": {"id": "...", "bytes": 0}}``.
     As aulas sem ``drive`` usam ``canal/downloads/<slug>-*.pdf``.
  3. Rode ``python3 scripts_admin/build_canal_youtube.py``. O script gera a página e
     atualiza caminhos e hashes do item ``release-canal-youtube`` no registro
     editorial. Ele não muda autorização nem revisão.
  4. Confira com ``python3 scripts_admin/build_canal_youtube.py --check``.

Os endereços dos PDFs ficam nas descrições dos vídeos: não renomeie um slug publicado.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANAL = ROOT / "canal"
DATA = CANAL / "data/aulas.json"
PAGE = CANAL / "index.html"
REGISTRY = ROOT / "data/editorial/registry.json"
REGISTRY_ITEM_ID = "release-canal-youtube"
PAGE_URL = "https://aldenirfilho.github.io/aldenirmed89/canal/"
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
VIDEO_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")
PLAYLIST_RE = re.compile(r"^https://www\.youtube\.com/playlist\?list=[A-Za-z0-9_-]+$")
DRIVE_FOLDER_RE = re.compile(r"^https://drive\.google\.com/drive/folders/[A-Za-z0-9_-]+$")
DRIVE_ID_RE = re.compile(r"^[A-Za-z0-9_-]{20,}$")
EXTERNAL = 'target="_blank" rel="noopener noreferrer"'

STYLE = """
    :root{color-scheme:dark;--bg:#071426;--paper:#0f2238;--ink:#eef4fa;--muted:#b3c3d4;--line:#29435e;--cyan:#4fe0d8;--gold:#ffd147;font:17px/1.6 "Outfit",system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--ink);background:var(--bg)}
    *{box-sizing:border-box}body{margin:0}a{color:inherit;text-underline-offset:4px}a:hover{color:var(--cyan)}a:focus-visible{outline:3px solid var(--gold);outline-offset:3px}
    .wrap{width:min(1160px,calc(100% - 40px));margin-inline:auto}
    .skip{position:absolute;top:-100px;left:16px;background:var(--paper);padding:10px;z-index:10}.skip:focus{top:8px}
    .top{display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap;padding-block:20px;border-bottom:1px solid var(--line)}
    .brand{display:flex;gap:12px;align-items:center;text-decoration:none;font-weight:700;font-size:19px}
    nav{display:flex;gap:6px 18px;flex-wrap:wrap;font-size:15px}nav a{padding-block:6px}
    .hero{padding-block:48px 12px;max-width:780px;margin-left:max(20px,calc((100% - 1160px)/2))}
    h1{font-size:clamp(31px,5vw,54px);line-height:1.1;margin:0 0 16px;text-wrap:balance}h2{font-size:clamp(25px,3vw,33px);line-height:1.2;margin:0 0 6px}h3{font-size:19px;line-height:1.3;margin:0 0 8px}
    .lead{font-size:19px;margin:0 0 24px;color:var(--muted)}
    .actions{display:flex;gap:12px;flex-wrap:wrap}
    .button{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:11px 20px;border:1px solid var(--line);border-radius:8px;text-decoration:none;font-weight:600;background:var(--paper)}
    .button:hover{border-color:var(--cyan)}.primary{background:var(--gold);border-color:var(--gold);color:#101a27}.primary:hover{color:#101a27;background:#ffe08a}
    .trilha{padding-block:40px 0}.trilha-topo{display:flex;justify-content:space-between;align-items:end;gap:12px 24px;flex-wrap:wrap;margin-bottom:20px}.trilha-topo p{margin:0;color:var(--muted)}
    .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,330px),1fr));gap:22px;margin:0;padding:0;list-style:none}
    .aula{display:flex;flex-direction:column;border:1px solid var(--line);border-radius:12px;background:var(--paper);overflow:hidden}
    .capa{position:relative;display:block}.capa img{display:block;width:100%;height:auto;aspect-ratio:16/9}
    .tempo{position:absolute;right:10px;bottom:10px;background:rgba(3,10,20,.88);color:#fff;font-size:14px;font-weight:600;padding:2px 8px;border-radius:5px}
    .corpo{display:flex;flex-direction:column;flex:1;padding:18px 18px 16px}.corpo p{margin:0 0 16px;font-size:16px;color:var(--muted)}
    .links{display:grid;gap:8px;margin-top:auto}.links a{display:flex;justify-content:space-between;gap:10px;align-items:center;min-height:46px;padding:8px 14px;border:1px solid var(--line);border-radius:8px;text-decoration:none;font-weight:600;font-size:16px}
    .links a:hover{border-color:var(--cyan)}.links small{font-weight:400;font-size:14px;color:var(--muted);white-space:nowrap}
    .aviso{margin-block:48px 40px;border:1px solid var(--line);border-radius:12px;padding:22px 24px;background:var(--paper)}.aviso p{margin:8px 0 0;color:var(--muted)}
    footer{border-top:1px solid var(--line);padding-block:22px 36px;font-size:15px;color:var(--muted)}
"""


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def size_label(size: int) -> str:
    return f"{size / 1_000_000:.1f} MB".replace(".", ",")


def drive_url(file_id: str) -> str:
    return f"https://drive.google.com/file/d/{file_id}/view"


def local_files(lesson: dict) -> list[tuple[str, str]]:
    """PDFs guardados no repositório: rótulo e caminho relativo a ``canal/``."""
    slug = lesson["slug"]
    files = []
    if "drive" not in lesson:
        files = [
            ("Apostila", f"downloads/{slug}-apostila.pdf"),
            ("Slides", f"downloads/{slug}-slides.pdf"),
        ]
    return files + [(extra["rotulo"], f"downloads/{extra['arquivo']}") for extra in lesson.get("extras", [])]


def drive_files(lesson: dict) -> list[tuple[str, dict]]:
    """PDFs guardados no Google Drive: rótulo e ``{"id", "bytes"}``."""
    if "drive" not in lesson:
        return []
    return [("Apostila", lesson["drive"]["apostila"]), ("Slides", lesson["drive"]["slides"])]


def load() -> dict:
    data = json.loads(DATA.read_text(encoding="utf-8"))
    tracks = {track["id"] for track in data["trilhas"]}
    for track in data["trilhas"]:
        if track["playlist"] and not PLAYLIST_RE.match(track["playlist"]):
            raise ValueError(f"Playlist inválida: {track['id']}")
    if not DRIVE_FOLDER_RE.match(data["canal"]["pastaDrive"]):
        raise ValueError("Pasta do Google Drive inválida")
    seen: set[str] = set()
    for lesson in data["aulas"]:
        slug = lesson["slug"]
        if not SLUG_RE.match(slug) or not VIDEO_RE.match(lesson["videoId"]):
            raise ValueError(f"slug ou videoId inválido: {slug}")
        if slug in seen or lesson["videoId"] in seen:
            raise ValueError(f"Aula repetida: {slug}")
        seen |= {slug, lesson["videoId"]}
        if lesson["trilha"] not in tracks:
            raise ValueError(f"Trilha desconhecida em {slug}: {lesson['trilha']}")
        for relative in [path for _, path in local_files(lesson)] + [f"capas/{slug}.webp"]:
            if not (CANAL / relative).is_file():
                raise ValueError(f"Arquivo ausente: canal/{relative}")
        for label, item in drive_files(lesson):
            if not DRIVE_ID_RE.match(item["id"]) or not isinstance(item["bytes"], int) or item["bytes"] <= 0:
                raise ValueError(f"{label} do Google Drive inválida em {slug}")
    return data


def render_lesson(lesson: dict) -> str:
    title = esc(lesson["titulo"])
    video = f"https://www.youtube.com/watch?v={lesson['videoId']}"
    links = "".join(
        f'<a href="{drive_url(item["id"])}" {EXTERNAL} aria-label="{esc(label)} em PDF no Google Drive: {title}">'
        f"<span>{esc(label)} ↗</span><small>PDF · {size_label(item['bytes'])}</small></a>"
        for label, item in drive_files(lesson)
    ) + "".join(
        f'<a href="{esc(path)}" aria-label="{esc(label)} em PDF: {title}"><span>{esc(label)}</span>'
        f"<small>PDF · {size_label((CANAL / path).stat().st_size)}</small></a>"
        for label, path in local_files(lesson)
    )
    return (
        f'        <li class="aula" id="{esc(lesson["slug"])}">'
        f'<a class="capa" href="{video}" {EXTERNAL} tabindex="-1" aria-hidden="true">'
        f'<img src="capas/{esc(lesson["slug"])}.webp" alt="" width="640" height="360" loading="lazy" decoding="async">'
        f'<span class="tempo">{esc(lesson["duracao"])}</span></a>'
        f'<div class="corpo"><h3>{title}</h3><p>{esc(lesson["resumo"])}</p>'
        f'<div class="links"><a href="{video}" {EXTERNAL} aria-label="Assistir no YouTube: {title}">'
        f'<span>▶ Assistir no YouTube</span><small>{esc(lesson["duracao"])}</small></a>{links}</div></div></li>'
    )


def render(data: dict) -> str:
    channel = data["canal"]["url"]
    sections = []
    for track in data["trilhas"]:
        lessons = [lesson for lesson in data["aulas"] if lesson["trilha"] == track["id"]]
        if not lessons:
            continue
        playlist = (
            f'<a class="button" href="{esc(track["playlist"])}" {EXTERNAL}>Abrir a playlist ↗</a>'
            if track["playlist"]
            else ""
        )
        cards = "\n".join(render_lesson(lesson) for lesson in lessons)
        sections.append(
            f'    <section class="trilha wrap" id="trilha-{track["id"]}" aria-labelledby="t-{track["id"]}">\n'
            f'      <div class="trilha-topo"><div><h2 id="t-{track["id"]}">{esc(track["titulo"])}</h2>'
            f'<p>{esc(track["descricao"])}</p></div>{playlist}</div>\n'
            f'      <ul class="grid">\n{cards}\n      </ul>\n    </section>'
        )
    return f"""<!doctype html>
<html lang="pt-BR">
<!-- Gerado por scripts_admin/build_canal_youtube.py a partir de canal/data/aulas.json. Não edite à mão. -->
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="theme-color" content="#071426">
  <meta name="description" content="Aulas do canal AldenirMed89 no YouTube, com apostila e slides em PDF para baixar de graça: UTI, Clínica Médica, TEMI e método de estudo.">
  <title>Aulas do canal no YouTube, com apostila e slides | AldenirMed 360X</title>
  <link rel="canonical" href="{PAGE_URL}">
  <link rel="icon" href="../favicon.ico">
  <style>{STYLE}  </style>
</head>
<body>
  <a class="skip" href="#conteudo">Pular para o conteúdo</a>
  <header class="top wrap">
    <a class="brand" href="../index.html"><img src="../assets/icons/aldenirmed89-aerospace-orbital-192.png" width="42" height="42" alt=""><span>AldenirMed 360X</span></a>
    <nav aria-label="Acessos principais"><a href="../index.html#canal-youtube">Portal médico</a><a href="../questoes/index.html">Banco de questões</a><a href="../03_Calculadoras_E_Apps/index.html">Calculadoras</a><a href="{esc(channel)}" {EXTERNAL}>Canal no YouTube ↗</a></nav>
  </header>
  <main id="conteudo">
    <section class="hero" aria-labelledby="titulo">
      <h1 id="titulo">Assista à aula. Leve a apostila e os slides.</h1>
      <p class="lead">Todas as aulas do canal {esc(data["canal"]["nome"])} no YouTube, com o material em PDF. É gratuito e não pede cadastro.</p>
      <div class="actions"><a class="button primary" href="{esc(channel)}?sub_confirmation=1" {EXTERNAL}>Inscrever-se no canal ↗</a><a class="button" href="#trilha-uti">Ir para UTI e Clínica Médica</a><a class="button" href="{esc(data["canal"]["pastaDrive"])}" {EXTERNAL}>Todos os PDFs no Google Drive ↗</a></div>
    </section>
{chr(10).join(sections)}
    <section class="aviso wrap" aria-labelledby="aviso">
      <h2 id="aviso">Antes de usar no plantão</h2>
      <p>O material é educacional e está em revisão médica. Não substitui avaliação do paciente, bula nem protocolo do seu serviço. Os casos são fictícios e a narração dos vídeos é gerada por inteligência artificial.</p>
      <p>Os PDFs podem ser compartilhados com crédito ao autor. Encontrou um erro? Comente no vídeo da aula, sem dados de pacientes.</p>
    </section>
  </main>
  <footer class="wrap">AldenirMed 360X · Dr. Aldenir Rocha · <a href="../index.html">Voltar à página inicial</a></footer>
</body>
</html>
"""


def public_paths(data: dict) -> list[str]:
    paths = ["canal/index.html", "canal/data/aulas.json"]
    for lesson in data["aulas"]:
        paths.append(f"canal/capas/{lesson['slug']}.webp")
        paths += [f"canal/{path}" for _, path in local_files(lesson)]
    return paths


def registry_state(data: dict) -> tuple[dict, bool]:
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    item = next((entry for entry in registry["items"] if entry["id"] == REGISTRY_ITEM_ID), None)
    if item is None:
        raise ValueError(f"Item {REGISTRY_ITEM_ID} ausente no registro editorial")
    paths = public_paths(data)
    evidence = [{"path": path, "sha256": digest(ROOT / path)} for path in paths]
    current = item.get("paths") == paths and item.get("assetEvidence") == evidence
    item["paths"], item["assetEvidence"] = paths, evidence
    return registry, current


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="falha se a página ou o registro estiver desatualizado")
    args = parser.parse_args()
    try:
        data = load()
        page = render(data)
        if args.check:
            if not PAGE.is_file() or PAGE.read_text(encoding="utf-8") != page:
                raise ValueError("canal/index.html desatualizado; rode o script sem --check")
            if not registry_state(data)[1]:
                raise ValueError("Registro editorial do canal desatualizado; rode o script sem --check")
        else:
            PAGE.write_text(page, encoding="utf-8")
            registry, _ = registry_state(data)
            REGISTRY.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except (OSError, KeyError, ValueError) as error:
        print(f"❌ {error}", file=sys.stderr)
        return 1
    print(f"✅ Canal: {len(data['aulas'])} aulas com apostila e slides")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
