#!/usr/bin/env python3
"""Gera o Blog de Plantão UTI (dúvidas do dia a dia) a partir de Markdown.

Fonte canônica: ``25_Blog_Plantao/posts/*.md`` (um arquivo por post, com
frontmatter). Saída pública (versionada, como os créditos do autor):

* ``blog-plantao/index.html``            índice, mais recentes primeiro, filtro por tags
* ``blog-plantao/<slug>/index.html``     página de cada post
* ``blog-plantao/data/posts.json``       feed simples para outras páginas
* bloco ``BLOGPLANTAO`` no topo da página inicial (atualização contínua, 5 posts mais recentes)

Publicar um post novo (várias vezes ao dia, se quiser):
  1. Copie ``25_Blog_Plantao/MODELO_POST.md`` para
     ``25_Blog_Plantao/posts/AAAA-MM-DD-HHMM-slug.md`` e preencha.
  2. Rode ``python3 scripts_admin/build_blog_plantao.py``.
     O script também acrescenta os caminhos novos ao item
     ``release-blog-plantao-uti`` do registro editorial (não muda aprovações).
  3. Confira com ``python3 scripts_admin/build_blog_plantao.py --check``.

O script nunca apaga páginas antigas: um post removido da pasta só deixa de
aparecer no índice, e o ``--check`` avisa da página órfã.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = ROOT / "25_Blog_Plantao/posts"
OUT_DIR = ROOT / "blog-plantao"
INDEX = OUT_DIR / "index.html"
FEED = OUT_DIR / "data/posts.json"
COVERS = json.loads((OUT_DIR / "data/capas.json").read_text(encoding="utf-8"))
REGISTRY = ROOT / "data/editorial/registry.json"
HOME = ROOT / "index.html"
HOME_START = "<!-- BLOGPLANTAO:INICIO (gerado por scripts_admin/build_blog_plantao.py) -->"
HOME_END = "<!-- BLOGPLANTAO:FIM -->"
HOME_LIMIT = 5
REGISTRY_ITEM_ID = "release-blog-plantao-uti"
BASE_URL = "https://aldenirfilho.github.io/aldenirmed89/blog-plantao/"
SITE_URL = "https://aldenirfilho.github.io/aldenirmed89/"
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2})?(?:[+-]\d{2}:\d{2}|Z)$")
REQUIRED = ("title", "slug", "date", "tags", "tema", "nivel", "resumo",
            "fontes_a_verificar", "links_relacionados")
NIVEIS = {"básico", "intermediário", "avançado"}
MONTHS = ("jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez")


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


# ── Frontmatter (subconjunto de YAML: escalares, listas "- x" e [a, b]) ──────

def _scalar(raw: str) -> str:
    raw = raw.strip()
    if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in "\"'":
        return raw[1:-1]
    return raw


def parse_post(text: str, name: str) -> tuple[dict, str]:
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.DOTALL)
    if not match:
        raise ValueError(f"{name}: frontmatter ausente")
    meta: dict = {}
    current = None
    for line in match.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        item = re.match(r"^\s+-\s+(.*)$", line)
        if item and current is not None:
            meta[current].append(_scalar(item.group(1)))
            continue
        pair = re.match(r"^([A-Za-z_][\w-]*)\s*:\s*(.*)$", line)
        if not pair:
            raise ValueError(f"{name}: linha de frontmatter inválida: {line!r}")
        key, value = pair.group(1), pair.group(2).strip()
        if value == "":
            meta[key] = []
            current = key
        elif value.startswith("[") and value.endswith("]"):
            meta[key] = [_scalar(v) for v in value[1:-1].split(",") if v.strip()]
            current = None
        else:
            meta[key] = _scalar(value)
            current = None
    return meta, match.group(2)


def validate(meta: dict, name: str) -> None:
    missing = [k for k in REQUIRED if k not in meta or meta[k] in ("", [])]
    if missing:
        raise ValueError(f"{name}: campos obrigatórios ausentes: {', '.join(missing)}")
    if not SLUG_RE.match(meta["slug"]):
        raise ValueError(f"{name}: slug inválido (use minúsculas, números e hífens)")
    if not DATE_RE.match(meta["date"]):
        raise ValueError(f"{name}: date deve ser ISO com hora e fuso, ex.: 2026-12-09T09:40-03:00")
    for key in ("tags", "fontes_a_verificar", "links_relacionados"):
        if not isinstance(meta[key], list):
            raise ValueError(f"{name}: {key} deve ser uma lista")
    if meta["nivel"] not in NIVEIS:
        raise ValueError(f"{name}: nivel deve ser um de {sorted(NIVEIS)}")
    for link in meta["links_relacionados"]:
        if "|" not in link:
            raise ValueError(f"{name}: link relacionado deve ser 'Título | caminho': {link!r}")
        target = link.split("|", 1)[1].strip()
        if not re.match(r"^https://", target):
            local = target.split("#", 1)[0]
            if local.startswith("/") or ".." in local or not (ROOT / local).exists():
                raise ValueError(f"{name}: link relacionado inexistente no repositório: {target!r}")


# ── Markdown mínimo, sem dependências ───────────────────────────────────────

def inline(text: str, prefix: str) -> str:
    out = esc(text)
    codes: list[str] = []

    def keep_code(m: re.Match) -> str:
        codes.append(f"<code>{m.group(1)}</code>")
        return f"\x00{len(codes) - 1}\x00"

    out = re.sub(r"`([^`]+)`", keep_code, out)

    def link(m: re.Match) -> str:
        label, url = m.group(1), html.unescape(m.group(2))
        if re.match(r"^https://", url):
            return f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{label} ↗</a>'
        if url.startswith("#"):
            return f'<a href="{esc(url)}">{label}</a>'
        return f'<a href="{esc(prefix + url)}">{label}</a>'

    out = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, out)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", out)
    return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], out)


def slugify(text: str) -> str:
    import unicodedata
    base = unicodedata.normalize("NFD", text)
    base = "".join(c for c in base if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"[^a-z0-9]+", "-", base).strip("-")[:60] or "secao"


def markdown(md: str, prefix: str) -> tuple[str, list[tuple[str, str]]]:
    lines = md.strip("\n").splitlines()
    out: list[str] = []
    toc: list[tuple[str, str]] = []
    i = 0
    para: list[str] = []

    def flush() -> None:
        if para:
            out.append(f"<p>{inline(' '.join(para), prefix)}</p>")
            para.clear()

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            flush(); i += 1; continue
        if stripped.startswith("```"):
            flush()
            block = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                block.append(lines[i]); i += 1
            out.append(f"<pre><code>{esc(chr(10).join(block))}</code></pre>")
            i += 1; continue
        image = re.match(r"^!\[([^\]]+)\]\(([^)\s]+)\)$", stripped)
        if image:
            flush()
            alt, src = image.group(1), image.group(2)
            if not re.match(r"^https://", src):
                local = src.split("#", 1)[0]
                if local.startswith("/") or ".." in local or not (ROOT / local).is_file():
                    raise ValueError(f"imagem inexistente no repositório: {src!r}")
                src = prefix + src
            out.append(f'<figure><a href="{esc(src)}"><img src="{esc(src)}" alt="{esc(alt)}" loading="lazy" decoding="async"/></a>'
                       f'<figcaption>{inline(alt, prefix)}</figcaption></figure>')
            i += 1; continue
        heading = re.match(r"^(#{2,4})\s+(.*)$", stripped)
        if heading:
            flush()
            level = len(heading.group(1))
            title = heading.group(2).strip()
            anchor = slugify(title)
            if level == 2:
                toc.append((anchor, title))
            out.append(f'<h{level} id="{anchor}">{inline(title, prefix)}</h{level}>')
            i += 1; continue
        if re.match(r"^(-{3,}|\*{3,})$", stripped):
            flush(); out.append("<hr/>"); i += 1; continue
        if stripped.startswith(">"):
            flush()
            quote = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote.append(lines[i].strip()[1:].strip()); i += 1
            out.append(f"<blockquote><p>{inline(' '.join(quote), prefix)}</p></blockquote>")
            continue
        if stripped.startswith("|") and i + 1 < len(lines) and re.match(r"^\|?\s*:?-{3,}", lines[i + 1].strip()):
            flush()
            cells = lambda row: [c.strip() for c in row.strip().strip("|").split("|")]
            head = cells(stripped)
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(cells(lines[i])); i += 1
            th = "".join(f"<th scope=\"col\">{inline(c, prefix)}</th>" for c in head)
            body = "".join("<tr>" + "".join(f"<td>{inline(c, prefix)}</td>" for c in r) + "</tr>" for r in rows)
            out.append(f'<div class="tbl"><table><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>')
            continue
        bullet = re.match(r"^([-*]|\d+\.)\s+(.*)$", stripped)
        if bullet:
            flush()
            ordered = bullet.group(1)[0].isdigit()
            items = []
            while i < len(lines):
                m = re.match(r"^([-*]|\d+\.)\s+(.*)$", lines[i].strip())
                if not m or m.group(1)[0].isdigit() != ordered:
                    break
                text = m.group(2)
                i += 1
                while i < len(lines) and lines[i].startswith("  ") and lines[i].strip() \
                        and not re.match(r"^([-*]|\d+\.)\s+", lines[i].strip()):
                    text += " " + lines[i].strip(); i += 1
                items.append(f"<li>{inline(text, prefix)}</li>")
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>{''.join(items)}</{tag}>")
            continue
        para.append(stripped)
        i += 1
    flush()
    return "\n".join(out), toc


# ── Páginas ─────────────────────────────────────────────────────────────────

def when(iso: str) -> str:
    d = dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return f"{d.day:02d} {MONTHS[d.month - 1]} {d.year} · {d.hour:02d}h{d.minute:02d}"


def tag_key(tag: str) -> str:
    return slugify(tag)


CSS = """:root{--bg:#05070d;--panel:#0b1020;--line:#1d2742;--ink:#e8edf7;--mute:#9aa7c2;--acc:#5ad1ff;--acc2:#ffb347;--warn:#ff8a7a;
--font:'Outfit',system-ui,-apple-system,Segoe UI,sans-serif;--mono:'IBM Plex Mono',ui-monospace,monospace;--head:'Syne',var(--font)}
html.a11y-light{--bg:#f6f7fb;--panel:#fff;--line:#d9deea;--ink:#121826;--mute:#4f5b75;--acc:#0068a8;--acc2:#a85a00;--warn:#b3261e}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.65 var(--font)}
a{color:var(--acc)}a:focus-visible,button:focus-visible,input:focus-visible{outline:3px solid var(--acc2);outline-offset:2px}
.skip{position:absolute;left:-999px}.skip:focus{left:12px;top:12px;background:var(--panel);padding:8px 12px;z-index:9}
.wrap{max-width:860px;margin:0 auto;padding:0 18px}
.top{border-bottom:1px solid var(--line);background:color-mix(in srgb,var(--bg) 88%,transparent);position:sticky;top:0;z-index:5;backdrop-filter:blur(8px)}
.top .wrap{display:flex;align-items:center;gap:14px;flex-wrap:wrap;padding:10px 18px}
.brand{display:flex;align-items:center;gap:10px;text-decoration:none;color:var(--ink);font:700 15px var(--head)}
.brand small{display:block;font:500 10px var(--mono);letter-spacing:.14em;color:var(--mute)}
.top nav{display:flex;gap:12px;flex-wrap:wrap;margin-left:auto;font-size:14px}.top nav a{text-decoration:none}
.hero{padding:34px 0 10px}.kicker{font:600 12px var(--mono);letter-spacing:.14em;text-transform:uppercase;color:var(--acc2)}
h1{font:800 clamp(26px,5vw,40px)/1.15 var(--head);margin:8px 0 12px}h2{font:700 22px/1.3 var(--head);margin:34px 0 10px;padding-top:8px;border-top:1px solid var(--line)}
h3{font:700 18px/1.35 var(--head);margin:22px 0 6px}.lead{color:var(--mute);font-size:18px}
.meta{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0;padding:0;list-style:none;font:500 13px var(--mono);color:var(--mute)}
.meta li{border:1px solid var(--line);border-radius:99px;padding:3px 10px}
.tags{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0;padding:0;list-style:none}
.tag{font:500 12px var(--mono);border:1px solid var(--line);border-radius:99px;padding:3px 10px;background:var(--panel);color:var(--ink);text-decoration:none;cursor:pointer}
.tag[aria-pressed=true]{background:var(--acc);color:#041018;border-color:var(--acc)}
.aviso{border:1px solid var(--line);border-left:4px solid var(--warn);background:var(--panel);border-radius:10px;padding:12px 16px;margin:18px 0;font-size:15px}
.tbl{overflow-x:auto;margin:14px 0}table{border-collapse:collapse;width:100%;font-size:15px}
th,td{border:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}th{background:var(--panel)}
blockquote{margin:16px 0;padding:10px 16px;border-left:4px solid var(--acc);background:var(--panel);border-radius:0 10px 10px 0}
figure{margin:22px 0}figure img{display:block;width:100%;height:auto;border-radius:14px;border:1px solid var(--line)}
figcaption{font-size:14px;color:var(--mute);margin-top:8px}
code{font-family:var(--mono);font-size:.9em}pre{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px;overflow-x:auto}
.toc{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:10px 16px;margin:16px 0;font-size:15px}.toc ol{margin:6px 0;padding-left:20px}
.cards{list-style:none;padding:0;margin:16px 0;display:grid;gap:14px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:16px 18px}
.card h2{border:0;margin:4px 0 6px;padding:0;font-size:20px}.card h2 a{color:var(--ink);text-decoration:none}.card h2 a:hover{color:var(--acc)}
.card p{margin:6px 0;color:var(--mute)}.when{font:500 12px var(--mono);color:var(--acc2)}
.tools{display:grid;gap:10px;margin:18px 0}.tools input{width:100%;padding:11px 14px;border-radius:10px;border:1px solid var(--line);background:var(--panel);color:var(--ink);font:16px var(--font)}
.count{font:500 13px var(--mono);color:var(--mute)}.side{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:12px 18px;margin:22px 0}
.side h2{border:0;margin:6px 0;padding:0;font-size:18px}.nav-posts{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;margin:26px 0}
footer{border-top:1px solid var(--line);margin-top:40px;padding:20px 0 40px;color:var(--mute);font-size:14px}
.crumbs ol{display:flex;flex-wrap:wrap;gap:6px;list-style:none;margin:16px 0 0;padding:0;font:500 13px var(--mono);color:var(--mute)}
.crumbs li+li::before{content:"›";margin-right:6px;color:var(--mute)}.crumbs a{text-decoration:none}
.atalhos{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:6px 14px;padding-left:18px}
html{scroll-padding-top:100px}.wrap,.tools,.card-text,.filters,.filters details,.card,.tags li{min-width:0;overflow-wrap:anywhere}
.card[hidden]{display:none}.card{display:grid;position:relative;grid-template-columns:minmax(160px,31%) minmax(0,1fr);gap:18px;align-items:start}
.bp-thumb{display:block;width:100%;height:auto;border-radius:10px}.card h2 a:after{content:"";position:absolute;inset:0;border-radius:14px}
.card:focus-within,.card:hover{border-color:var(--acc)}.card .tag{cursor:default;display:inline-block}
.tools input{min-width:0}.filters{display:flex;align-items:flex-start;justify-content:space-between;gap:10px;flex-wrap:wrap}
.filters summary,.filters button{cursor:pointer;color:var(--acc);font:600 15px var(--font);padding:10px;border:1px solid var(--line);border-radius:9px;background:var(--panel);width:fit-content}
.filters .tag{font-size:14px;max-width:100%}.filters .tag[aria-pressed=true]{background:var(--acc)}
.count{margin:0}.editorial-cover{margin:16px 0}.editorial-cover figcaption{font-size:13px}.top nav a{padding:5px 0}
@media(max-width:660px){.top{position:static}.top nav{margin-left:0;gap:5px 15px}.top .wrap{gap:6px}html{scroll-padding-top:12px}.card{grid-template-columns:minmax(0,1fr);padding:12px;gap:10px}.hero{padding-top:18px}.meta li{max-width:100%}.wrap{padding-inline:14px}}
.boletim-blog{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px 20px;margin:18px 0;padding:16px 18px;border:1px solid var(--line);border-radius:14px;background:linear-gradient(115deg,color-mix(in srgb,var(--acc) 9%,var(--panel)),var(--panel))}
.boletim-blog>div{flex:1 1 310px;min-width:0}.boletim-blog strong{display:block;color:var(--ink);font-size:18px;line-height:1.35}
.boletim-blog p{margin:5px 0 0;font-size:15px;line-height:1.5;color:var(--mute)}
.boletim-blog a{display:inline-flex;align-items:center;justify-content:center;min-height:44px;line-height:1.35;padding:10px 16px;border-radius:10px;background:var(--acc);color:var(--bg);font-weight:700;text-decoration:none;font-size:16px}
.boletim-blog a:hover{text-decoration:underline}
@media(max-width:520px){.boletim-blog a{width:100%}}
@media print{.boletim-blog,.editorial-cover,.top,.tools,.nav-posts,.crumbs{display:none}body{background:#fff;color:#000}}"""

PREFS = """(()=>{try{const p=JSON.parse(localStorage.getItem('antigravity:a11y:v1')||'{}');const c=p&&p.contrast===true;const t=p&&p.theme;
const light=!c&&(t==='light'||(t==='system'&&matchMedia('(prefers-color-scheme: light)').matches)||(!['dark','light','system'].includes(t)&&p&&p.clarity===true));
const r=document.documentElement;r.classList.toggle('a11y-contrast',c);r.classList.toggle('a11y-light',light);r.style.colorScheme=light?'light':'dark';}catch(_){}})();"""

INDEX_JS = """(()=>{const q=document.getElementById('blogBusca');const cards=[...document.querySelectorAll('.card')];
const chips=[...document.querySelectorAll('button.tag')];const out=document.getElementById('blogContagem');const empty=document.getElementById('blogVazio');
const norm=s=>s.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase();const idx=cards.map(c=>norm(c.textContent+' '+c.dataset.tags.replace(/-/g,' ')));
const clear=document.getElementById('clearFilter');
let tag=new URLSearchParams(location.search).get('tag')||'';
if(!chips.some(b=>b.dataset.tag===tag))tag='';
const tagNames=new Map(chips.map(b=>[b.dataset.tag,b.textContent]));
function apply(){const term=norm(q.value.trim()).split(/\\s+/);clear.hidden=!tag&&!q.value;let n=0;cards.forEach((c,i)=>{const okTag=!tag||(' '+c.dataset.tags+' ').includes(' '+tag+' ');
const ok=okTag&&term.every(t=>idx[i].includes(t));c.hidden=!ok;if(ok)n++;});
chips.forEach(b=>b.setAttribute('aria-pressed',b.dataset.tag===tag?'true':'false'));
out.textContent=n+(n===1?' post':' posts')+(tag?' · '+tagNames.get(tag):'');empty.hidden=n>0;
const u=new URL(location.href);if(tag)u.searchParams.set('tag',tag);else u.searchParams.delete('tag');history.replaceState(null,'',u);}
chips.forEach(b=>b.addEventListener('click',()=>{tag=tag===b.dataset.tag?'':b.dataset.tag;apply();b.closest("details").open=false;q.focus({preventScroll:true});q.scrollIntoView({block:"center"});}));
clear.addEventListener('click',()=>{q.value='';tag='';apply();q.focus();});
q.addEventListener('keydown',e=>{if(e.key==='Escape'){e.preventDefault();clear.click();}});
q.addEventListener('input',apply);document.addEventListener('keydown',e=>{if(e.key==='/'&&!e.ctrlKey&&!e.metaKey&&!e.altKey&&!e.target.closest('input,textarea,select,[contenteditable]')){e.preventDefault();q.focus();}});apply();})();"""


def cover(slug: str, *, small=False, home=False) -> str:
    alt = COVERS.get(slug, "").strip()
    if not alt or not SLUG_RE.fullmatch(slug):
        raise ValueError(f"Falta capa com descrição em blog-plantao/data/capas.json para {slug}")
    for filename in ("capa.webp", "mini.webp"):
        if not (OUT_DIR / slug / "img" / filename).is_file():
            raise ValueError(f"Imagem ausente: {slug}/img/{filename}")
    if small:
        src = ("blog-plantao/" if home else "") + slug + "/img/mini.webp"
        return f'<img class="bp-thumb" src="{src}" alt="" width="448" height="252" loading="lazy" decoding="async"/>'
    return (f'<figure class="editorial-cover"><img class="post-cover" src="./img/capa.webp" '
            f'srcset="./img/mini.webp 448w, ./img/capa.webp 1200w" sizes="(max-width: 860px) 94vw, 824px" '
            f'alt="{esc(alt)}" width="1200" height="675" decoding="async"/>'
            '<figcaption>Ilustração editorial gerada com IA para identificar o tema.</figcaption></figure>')


def head(title: str, description: str, url: str, prefix: str, slug: str = "") -> str:
    share = (f'<meta property="og:image" content="{BASE_URL}{esc(slug)}/img/capa.webp"/>'
             f'<meta property="og:image:alt" content="{esc(COVERS[slug])}"/>'
             '<meta name="twitter:card" content="summary_large_image"/>') if slug else ""
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}"/>
<meta property="og:title" content="{esc(title)}"/>
<meta property="og:description" content="{esc(description)}"/>
<meta property="og:url" content="{esc(url)}"/>
<meta property="og:type" content="article"/>
{share}
<meta name="theme-color" content="#05070d"/>
<meta name="color-scheme" content="dark light"/>
<link rel="canonical" href="{esc(url)}"/>
<link rel="icon" type="image/x-icon" href="{prefix}assets/icons/360x-v1/favicon.ico" sizes="64x64"/>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=IBM+Plex+Mono:wght@400;500;600&family=Outfit:wght@400;500;600;700&display=swap" rel="stylesheet"/>
<script>{PREFS}</script>
<style>{CSS}</style>
</head>
<body>
<a class="skip" href="#conteudo">Pular para o conteúdo</a>
<header class="top">
  <div class="wrap">
    <a class="brand" href="{prefix}index.html" aria-label="AldenirMed 360X: voltar ao início">
      <img src="{prefix}assets/brand-360x/aldenirmed-360x-mark.svg" alt="" width="34" height="34"/>
      <span>AldenirMed 360X<small>BLOG DE PLANTÃO UTI</small></span>
    </a>
    <nav aria-label="Navegação do blog">
      <a href="{prefix}blog-plantao/index.html">🩺 Todos os posts</a>
      <a href="{prefix}calculadoras/index.html">🧮 Calculadoras</a>
      <a href="{prefix}ecossistema/index.html#sites-publicos">Projetos 360X</a>
      <a href="{prefix}index.html#blog-plantao">↩ Início</a>
    </nav>
  </div>
</header>
"""


BULLETIN = """<aside class="boletim-blog" aria-label="Boletim do Blog de Plantão">
  <div><strong>Receba o Blog de Plantão por e-mail</strong>
    <p>Assinatura gratuita. Até um resumo por dia, se houver novidades. Você pode cancelar pelo e-mail.</p>
  </div>
  <a href="https://associados-aldenirmed-360x.aldenirmed.chatgpt.site/?canal=blog#boletim" rel="noreferrer">Assinar ou gerenciar</a>
</aside>"""


FOOTER = """<footer>
  <div class="wrap">
    <p>Blog de Plantão UTI · AldenirMed 360X. Conteúdo educacional autoral, escrito a partir de dúvidas reais de plantão,
    sem dados de pacientes. Não substitui julgamento clínico, diretrizes atualizadas nem o protocolo da sua instituição.</p>
    <p><a href="https://aldenirfilho.github.io/aldenirmed89/mapa-do-site.html">🗺️ Mapa do site</a></p>
  </div>
</footer>
"""


GENERIC_TAGS = {"temi", "flashcards", "concursos", "doses", "raciocinio-clinico", "semiologia", "enfermagem"}


def topic_tags(post: dict) -> set[str]:
    return {tag_key(t) for t in post["meta"]["tags"]} - GENERIC_TAGS


def related_posts(post: dict, posts: list[dict], limit: int = 3) -> list[dict]:
    """Posts que compartilham tags temáticas (ignora tags genéricas como TEMI)."""
    mine = topic_tags(post)
    explicit = {raw.split("|", 1)[1].strip() for raw in post["meta"]["links_relacionados"]}
    scored = []
    for i, other in enumerate(posts):
        if other is post:
            continue
        if f"blog-plantao/{other['meta']['slug']}/index.html" in explicit:
            continue
        shared = len(mine & topic_tags(other))
        if shared:
            scored.append((-shared, i, other))
    return [o for _, _, o in sorted(scored, key=lambda x: (x[0], x[1]))[:limit]]


def render_post(post: dict, newer: dict | None, older: dict | None, posts: list[dict] | None = None) -> str:
    prefix = "../../"
    meta = post["meta"]
    body, toc = markdown(post["body"], prefix)
    toc_html = ""
    if len(toc) >= 3:
        toc_html = '<nav class="toc" aria-label="Neste post"><strong>Neste post</strong><ol>' + "".join(
            f'<li><a href="#{a}">{inline(t, prefix)}</a></li>' for a, t in toc) + "</ol></nav>"
    tags = "".join(
        f'<li><a class="tag" href="../index.html?tag={esc(tag_key(t))}">#{esc(t)}</a></li>' for t in meta["tags"])
    fontes = "".join(f"<li>{inline(f, prefix)}</li>" for f in meta["fontes_a_verificar"])
    links = []
    for raw in meta["links_relacionados"]:
        label, target = (part.strip() for part in raw.split("|", 1))
        if target.startswith("https://"):
            links.append(f'<li><a href="{esc(target)}" target="_blank" rel="noopener noreferrer">{esc(label)} ↗</a></li>')
        else:
            links.append(f'<li><a href="{esc(prefix + target)}">{esc(label)}</a></li>')
    related = related_posts(post, posts or [])
    related_html = ""
    if related:
        related_html = ('<section class="side" aria-labelledby="mais-titulo"><h2 id="mais-titulo">🩺 Mais dúvidas de plantão sobre o tema</h2><ul>'
                        + "".join(f'<li><a href="../{esc(o["meta"]["slug"])}/index.html">{esc(o["meta"]["title"])}</a></li>' for o in related)
                        + "</ul></section>")
    crumbs = (f'<nav class="crumbs" aria-label="Você está em"><ol><li><a href="{prefix}index.html">Início</a></li>'
              f'<li><a href="../index.html">Blog de Plantão</a></li><li aria-current="page">{esc(meta["tema"])}</li></ol></nav>')
    crumbs_ld = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Início", "item": SITE_URL},
        {"@type": "ListItem", "position": 2, "name": "Blog de Plantão UTI", "item": BASE_URL},
        {"@type": "ListItem", "position": 3, "name": meta["title"], "item": BASE_URL + meta["slug"] + "/"}]},
        ensure_ascii=False).replace("</", "<\\/")
    nav = '<nav class="nav-posts" aria-label="Outros posts">'
    nav += f'<a href="../{esc(older["meta"]["slug"])}/index.html">← {esc(older["meta"]["title"])}</a>' if older else "<span></span>"
    nav += f'<a href="../{esc(newer["meta"]["slug"])}/index.html">{esc(newer["meta"]["title"])} →</a>' if newer else "<span></span>"
    nav += "</nav>"
    revisao = meta.get("revisao", "revisão médica do autor pendente")
    ensaio = meta.get("formato") == "ensaio"
    aviso = (
        "Exercício fictício, sem dados de pacientes. O uso de IA em prontuários e a revisão dos registros "
        "<strong>dependem do protocolo local</strong> e da supervisão da equipe responsável."
        if ensaio else
        """⚠️ Texto educacional para discussão entre profissionais. Doses e critérios citados reproduzem protocolos e normas publicados e
  <strong>dependem do protocolo local</strong>, do contexto do paciente e do julgamento da equipe assistente."""
    )
    url = BASE_URL + meta["slug"] + "/"
    return head(f"{meta['title']} · Blog de Plantão UTI · AldenirMed 360X", meta["resumo"], url, prefix, meta["slug"]) + f"""<main id="conteudo" tabindex="-1">
<article class="wrap">
  {crumbs}
  <script type="application/ld+json">{crumbs_ld}</script>
  <header class="hero">
    <span class="kicker">{"Ensaio" if ensaio else "Dúvida de plantão"} · {esc(meta['tema'])}</span>
    <h1>{esc(meta['title'])}</h1>
    <p class="lead">{esc(meta['resumo'])}</p>
    <a class="quick-read" href="#leitura">Ir à leitura ↓</a> · <a href="#fontes-titulo">Fontes</a>
    {cover(meta["slug"])}
    <ul class="meta" aria-label="Dados do post">
      <li><time datetime="{esc(meta['date'])}">🕒 {esc(when(meta['date']))}</time></li>
      <li>🎯 Nível {esc(meta['nivel'])}</li>
      <li>🧾 {esc(revisao)}</li>
    </ul>
    <ul class="tags" aria-label="Tags">{tags}</ul>
  </header>
  <p class="aviso" role="note" id="leitura" tabindex="-1">{aviso}</p>
  {toc_html}
  {body}
  <section class="side" aria-labelledby="fontes-titulo">
    <h2 id="fontes-titulo">🔎 Fontes a verificar</h2>
    <ul>{fontes}</ul>
  </section>
  <section class="side" aria-labelledby="links-titulo">
    <h2 id="links-titulo">🔗 {"Para explorar" if ensaio else "Temas relacionados no site"}</h2>
    <ul>{''.join(links)}</ul>
  </section>
  {related_html}
  {BULLETIN}
  <section class="side" aria-labelledby="atalhos-titulo">
    <h2 id="atalhos-titulo">🧰 Continue estudando</h2>
    <ul class="atalhos">
      <li><a href="{prefix}calculadoras/index.html">🧮 Calculadoras de UTI</a></li>
      <li><a href="{prefix}questoes/index.html">🏆 Banco de questões TEMI</a></li>
      <li><a href="{prefix}01_UpDown_Hub/index.html">↕️ UpDown · revisões</a></li>
      <li><a href="{prefix}02_Biblioteca_IA_Engine/index.html">📚 Biblioteca</a></li>
    </ul>
  </section>
  {nav}
</article>
</main>
{FOOTER}</body>
</html>
"""


def render_index(posts: list[dict]) -> str:
    prefix = "../"
    all_tags: dict[str, str] = {}
    for post in posts:
        for t in post["meta"]["tags"]:
            all_tags.setdefault(tag_key(t), t)
    chips = "".join(
        f'<li><button type="button" class="tag" data-tag="{esc(k)}" aria-pressed="false">#{esc(v)}</button></li>'
        for k, v in sorted(all_tags.items()))
    cards = []
    for post in posts:
        m = post["meta"]
        keys = " ".join(tag_key(t) for t in m["tags"])
        tags = "".join(f'<li><span class="tag">#{esc(t)}</span></li>' for t in m["tags"])
        cards.append(f"""<li class="card" data-tags="{esc(keys)}">
      <div class="card-visual">{cover(m["slug"], small=True)}</div>
      <div class="card-text"><time class="when" datetime="{esc(m['date'])}">🕒 {esc(when(m['date']))}</time> <span class="when">· {esc(m['tema'])} · {esc(m['nivel'])}</span>
      <h2><a href="{esc(m['slug'])}/index.html">{esc(m['title'])}</a></h2>
      <p>{esc(m['resumo'])}</p>
      <ul class="tags" aria-label="Tags">{tags}</ul></div>
    </li>""")
    total = len(posts)
    updated = when(posts[0]["meta"]["date"]) if posts else "—"
    return head("Blog de Plantão UTI · AldenirMed 360X",
                "Dúvidas reais de plantão de UTI e clínica médica, respondidas em formato curto, com evidência e referências.",
                BASE_URL, prefix) + f"""<main id="conteudo" tabindex="-1">
<div class="wrap">
  <section class="hero">
    <span class="kicker">Diário clínico · atualizado ao longo do dia</span>
    <h1>🩺 Blog de Plantão UTI</h1>
    <p class="lead">As dúvidas que aparecem no plantão, respondidas em formato curto: racional, evidência, conduta prática e pérolas de prova TEMI.
    Cada post nasce de uma pergunta real, sem dados de pacientes.</p>
    <ul class="meta" aria-label="Números do blog"><li>📝 {total} {'post' if total == 1 else 'posts'}</li><li>🕒 Último: {esc(updated)}</li><li>🔁 Mais recentes primeiro</li></ul>
  </section>
  {BULLETIN}
  <div class="tools">
    <label class="skip" for="blogBusca">Buscar nos posts</label>
    <input id="blogBusca" type="search" placeholder="Buscar tema ou medicamento ( / )" autocomplete="off"/>
    <div class="filters">
      <details><summary>Filtrar por assunto</summary><ul class="tags" aria-label="Filtrar por tag">{chips}</ul></details>
      <button id="clearFilter" type="button" hidden>Limpar filtros</button>
    </div>
    <p class="count" id="blogContagem" role="status" aria-live="polite">{total} posts</p>
  </div>
  <ol class="cards" reversed>
    {''.join(cards)}
  </ol>
  <p id="blogVazio" hidden>Nenhum post com esse filtro. Limpe a busca ou toque de novo na tag.</p>
  <p class="aviso" role="note">⚠️ Conteúdo educacional. Não substitui julgamento clínico, diretrizes atualizadas nem o protocolo da sua instituição.</p>
</div>
</main>
{FOOTER}<script>{INDEX_JS}</script>
</body>
</html>
"""


def render_home_block(posts: list[dict]) -> str:
    if not posts:
        return '\n    <p class="bp360-updated">Os primeiros posts estão a caminho.</p>\n    '
    latest = dt.datetime.fromisoformat(posts[0]["meta"]["date"].replace("Z", "+00:00"))
    items = []
    for p in posts[:HOME_LIMIT]:
        m = p["meta"]
        fresh = (latest - dt.datetime.fromisoformat(m["date"].replace("Z", "+00:00"))).total_seconds() < 86400
        badge = ' <span class="bp360-new">NOVO</span>' if fresh else ""
        items.append(
            f'<li><a href="blog-plantao/{esc(m["slug"])}/index.html">'
            + cover(m["slug"], small=True, home=True) +
            f'<time datetime="{esc(m["date"])}">🕒 {esc(when(m["date"]))} · {esc(m["tema"])}</time>'
            f'<b>{esc(m["title"])}{badge}</b><small>{esc(m["resumo"])}</small></a></li>')
    total = len(posts)
    count = f"{total} post publicado" if total == 1 else f"{total} posts publicados"
    return (f'\n    <p class="bp360-updated">Último post: {esc(when(posts[0]["meta"]["date"]))} · {count}</p>'
            f'\n    <ul class="bp360-list" aria-label="Posts mais recentes do Blog de Plantão">{"".join(items)}</ul>\n    ')


def home_with_block(posts: list[dict]) -> str:
    text = HOME.read_text(encoding="utf-8")
    start = text.find(HOME_START)
    end = text.find(HOME_END)
    if start < 0 or end < start:
        raise ValueError("index.html sem os marcadores BLOGPLANTAO:INICIO/FIM")
    return text[:start + len(HOME_START)] + render_home_block(posts) + text[end:]


# ── Orquestração ────────────────────────────────────────────────────────────

def load_posts() -> list[dict]:
    posts = []
    slugs: set[str] = set()
    for path in sorted(SOURCE_DIR.glob("*.md")):
        meta, body = parse_post(path.read_text(encoding="utf-8"), path.name)
        if str(meta.get("publicar", "sim")).lower() in ("nao", "não", "false", "no"):
            continue
        validate(meta, path.name)
        if meta["slug"] in slugs:
            raise ValueError(f"{path.name}: slug duplicado {meta['slug']}")
        slugs.add(meta["slug"])
        posts.append({"meta": meta, "body": body, "source": path.relative_to(ROOT).as_posix()})
    posts.sort(key=lambda p: dt.datetime.fromisoformat(p["meta"]["date"].replace("Z", "+00:00")), reverse=True)
    return posts


def outputs(posts: list[dict]) -> dict[Path, str]:
    files: dict[Path, str] = {INDEX: render_index(posts)}
    for i, post in enumerate(posts):
        newer = posts[i - 1] if i > 0 else None
        older = posts[i + 1] if i + 1 < len(posts) else None
        files[OUT_DIR / post["meta"]["slug"] / "index.html"] = render_post(post, newer, older, posts)
    feed = {
        "schema": "blog-plantao-uti/v1",
        "posts": [{
            "slug": p["meta"]["slug"], "title": p["meta"]["title"], "date": p["meta"]["date"],
            "tags": p["meta"]["tags"], "tema": p["meta"]["tema"], "nivel": p["meta"]["nivel"],
            "resumo": p["meta"]["resumo"], "url": f"blog-plantao/{p['meta']['slug']}/index.html",
            "source": p["source"],
            "thumbnail": f"blog-plantao/{p['meta']['slug']}/img/mini.webp",
        } for p in posts],
    }
    files[FEED] = json.dumps(feed, ensure_ascii=False, indent=2) + "\n"
    files[HOME] = home_with_block(posts)
    return files


def registry_paths(posts: list[dict], files: dict[Path, str]) -> list[str]:
    paths = {p.relative_to(ROOT).as_posix() for p in files if p != HOME}
    paths.update(p.relative_to(ROOT).as_posix() for p in OUT_DIR.rglob("*") if p.is_file())
    paths.update(p["source"] for p in posts)
    return sorted(paths)


def sync_registry(paths: list[str], check: bool) -> list[str]:
    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    item = next((it for it in data["items"] if it.get("id") == REGISTRY_ITEM_ID), None)
    if item is None:
        return [f"registro editorial sem o item {REGISTRY_ITEM_ID}"]
    missing = [p for p in paths if p not in item["paths"]]
    if not missing:
        return []
    if check:
        return [f"caminho fora do registro editorial: {p}" for p in missing]
    item["paths"] = sorted(set(item["paths"]) | set(missing))
    REGISTRY.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return []


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="só confere se a saída está em dia")
    args = parser.parse_args()
    posts = load_posts()
    files = outputs(posts)
    problems: list[str] = []
    for path, content in files.items():
        if args.check:
            if not path.exists() or path.read_text(encoding="utf-8") != content:
                problems.append(f"desatualizado: {path.relative_to(ROOT)} (rode build_blog_plantao.py)")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
    expected = {p.parent.name for p in files if p.name == "index.html" and p.parent != OUT_DIR}
    for page in OUT_DIR.glob("*/index.html"):
        if page.parent.name not in expected and page.parent.name != "data":
            print(f"aviso: página órfã sem post de origem: {page.relative_to(ROOT)}", file=sys.stderr)
    problems += sync_registry(registry_paths(posts, files), args.check)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    print(f"Blog de Plantão UTI: {len(posts)} post(s) {'conferidos' if args.check else 'gerados'}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
