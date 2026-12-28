#!/usr/bin/env python3
"""Gera a home em inglês (en/index.html) a partir da home em português.

A home PT (index.html) continua sendo a fonte única: visual, estrutura, scripts
e links são os mesmos. Este gerador só troca o texto visível usando o mapa
data/i18n/home.<lang>.json (chave = trecho exato em português). Assim toda
mudança na home PT sai automaticamente na versão EN; um trecho novo ainda sem
tradução aparece em português até ser incluído no mapa (o relatório de
cobertura aponta quais faltam).

Pensado para outros idiomas: o espanhol entra com data/i18n/home.es.json e
--lang es (saída es/index.html).

Uso:
  python3 scripts_admin/build_english_home.py            # regenera en/index.html
  python3 scripts_admin/build_english_home.py --check    # falha se en/ estiver desatualizado
  python3 scripts_admin/build_english_home.py --missing  # lista trechos sem tradução
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLIC_BASE_URL = "https://aldenirfilho.github.io/aldenirmed89/"
GENERATED_MARKER = "antigravity:i18n-home"

LANGS = {
    "en": {
        "html_lang": "en",
        "og_locale": "en_US",
        "switch_href": "index.html",
        "switch_label": "PT · Português",
        "switch_short": "PT",
        "switch_aria": "PT — abrir a versão em português",
        "switch_title": "Versão em português",
        "image_swaps": {
            "./assets/brand-360x/aldenirmed-360x-launch-card.png": "./assets/i18n/en/aldenirmed-360x-launch-card-en.png",
            "https://aldenirfilho.github.io/aldenirmed89/assets/icons/360x-v1/social-card.png": "https://aldenirfilho.github.io/aldenirmed89/assets/i18n/en/aldenirmed-360x-launch-card-en.png",
            "assets/videoaula/videoaula-360x-pt.mp4": "assets/videoaula/videoaula-360x-en.mp4",
            "assets/videoaula/videoaula-360x-pt.webp": "assets/videoaula/videoaula-360x-en.webp",
            'assets/videoaula/videoaula-360x-pt.vtt" srclang="pt-BR" label="Português': 'assets/videoaula/videoaula-360x-en.vtt" srclang="en" label="English',
            "assets/videoaula/videoaula-360x-pt.capitulos.json": "assets/videoaula/videoaula-360x-en.capitulos.json",
            "01_Modulos_Clinicos/Ventilacao_Mecanica/vg70/index.html": "01_Modulos_Clinicos/Ventilacao_Mecanica/vg70/en/index.html",
            "01_Modulos_Clinicos/Ventilacao_Mecanica/respiracrit.html": "01_Modulos_Clinicos/Ventilacao_Mecanica/en/respiracrit.html",
            "01_Modulos_Clinicos/Ventilacao_Mecanica/respirasense/index.html": "01_Modulos_Clinicos/Ventilacao_Mecanica/respirasense/en/index.html",
        },
    },
}

TOKEN_RE = re.compile(
    r"(<script\b.*?</script\s*>|<style\b.*?</style\s*>|<!--.*?-->|<[^>]+>)",
    re.S | re.I,
)
ATTR_RE = re.compile(
    r'(\s(?:title|aria-label|placeholder|alt|data-tooltip|data-label|content)=")([^"]*)(")'
)
TRANSLATABLE_META = re.compile(
    r'(name|property)="(description|og:description|og:title|og:image:alt|twitter:title|'
    r'twitter:description|twitter:image:alt|apple-mobile-web-app-title)"'
)

# Clique em âncora interna (#secao) continua na página EN mesmo com <base href="../">.
ANCHOR_SCRIPT = (
    "<script>/* " + GENERATED_MARKER + ": âncoras internas */"
    "document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^=\"#\"]');"
    "if(!a||e.defaultPrevented||e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey)return;"
    "var h=a.getAttribute('href');if(h.length<2){e.preventDefault();return;}"
    "var t=document.getElementById(decodeURIComponent(h.slice(1)));"
    "e.preventDefault();history.pushState(null,'',location.pathname+location.search+h);"
    "if(t){t.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'});"
    "if(!t.hasAttribute('tabindex')&&!/^(A|BUTTON|INPUT|SELECT|TEXTAREA)$/.test(t.tagName))t.setAttribute('tabindex','-1');"
    "t.focus({preventScroll:true});}},true);</script>"
)


MONTHS_PT = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
MONTHS_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
PT_DATE = r"(\d{1,2}) (" + "|".join(MONTHS_PT) + r") (\d{4}) · (\d{1,2})h(\d{2})"


def _en_date(match: re.Match) -> str:
    day, month, year, hour, minute = match.groups()
    return f"{MONTHS_EN[MONTHS_PT.index(month)]} {int(day)}, {year} · {int(hour):02d}:{minute}"


def load_mapping(lang: str) -> dict:
    data = json.loads((ROOT / f"data/i18n/home.{lang}.json").read_text(encoding="utf-8"))
    # Posts do Blog de Plantão: título, tema e resumo vêm de blog-plantao/data/posts.<lang>.json,
    # então um post novo só precisa da entrada nesse arquivo para sair traduzido na home.
    posts_pt = ROOT / "blog-plantao/data/posts.json"
    posts_tr = ROOT / f"blog-plantao/data/posts.{lang}.json"
    data.setdefault("text", {})
    data["blogTemas"] = {}
    if posts_pt.is_file() and posts_tr.is_file():
        translated = json.loads(posts_tr.read_text(encoding="utf-8")).get("posts", {})
        for post in json.loads(posts_pt.read_text(encoding="utf-8")).get("posts", []):
            entry = translated.get(post.get("slug"), {})
            for key in ("title", "resumo"):
                if post.get(key) and entry.get(key):
                    data["text"].setdefault(post[key], entry[key])
            if post.get("tema") and entry.get("tema"):
                data["blogTemas"][post["tema"]] = entry["tema"]
    return data


class Translator:
    def __init__(self, mapping: dict):
        self.html_map = {**mapping.get("attr", {}), **mapping.get("text", {})}
        self.js_map = mapping.get("js", {})
        self.replacements = mapping.get("scriptReplacements", [])
        self.blog_temas = mapping.get("blogTemas", {})
        self.hits: set[str] = set()
        self.missing: list[str] = []

    @staticmethod
    def _needs(value: str) -> bool:
        return bool(re.search(r"[A-Za-zÀ-ÿ]", value))

    def _pattern(self, core: str) -> str | None:
        """Linhas com data do feed do blog (mudam a cada post)."""
        match = re.fullmatch(r"Último post: " + PT_DATE + r" · (\d+) posts? publicados?", core)
        if match:
            total = int(match.group(6))
            date = _en_date(re.match(PT_DATE, core[len("Último post: "):]))
            return f"Latest post: {date} · {total} post{'s' if total != 1 else ''} published"
        match = re.fullmatch(r"🕒 " + PT_DATE + r" · (.+)", core)
        if match and match.group(6) in self.blog_temas:
            date = _en_date(re.match(PT_DATE, core[2:]))
            return f"🕒 {date} · {self.blog_temas[match.group(6)]}"
        return None

    def text(self, raw: str) -> str:
        core = raw.strip()
        if not core or not self._needs(core):
            return raw
        if core not in self.html_map:
            translated = self._pattern(core)
            if translated is not None:
                self.hits.add(core)
                start = raw.index(core)
                return raw[:start] + translated + raw[start + len(core):]
        if core in self.html_map:
            self.hits.add(core)
            start = raw.index(core)
            return raw[:start] + self.html_map[core] + raw[start + len(core):]
        self.missing.append(core)
        return raw

    def attr(self, value: str) -> str:
        core = value.strip()
        if core in self.html_map:
            self.hits.add(core)
            return value.replace(core, self.html_map[core])
        if core and self._needs(core):
            self.missing.append(core)
        return value

    def tag(self, tag: str) -> str:
        is_meta = tag.lower().startswith("<meta")
        if is_meta and not TRANSLATABLE_META.search(tag):
            return tag

        def repl(match: re.Match) -> str:
            name = match.group(1).strip().split("=")[0]
            if name == "content" and not is_meta:
                return match.group(0)
            return match.group(1) + self.attr(match.group(2)) + match.group(3)

        return ATTR_RE.sub(repl, tag)

    def script(self, block: str) -> str:
        for pt, en in sorted(self.js_map.items(), key=lambda item: -len(item[0])):
            replaced = False
            for quote in ("'", '"', "`"):
                needle = quote + pt + quote
                if needle in block:
                    block = block.replace(needle, quote + en + quote)
                    replaced = True
            if not replaced and pt in block and len(pt) > 24:
                block = block.replace(pt, en)
                replaced = True
            if replaced:
                self.hits.add(pt)
        return block


def translate_home(html: str, lang: str = "en", public_page: bool = False) -> tuple[str, Translator]:
    """Traduz a home PT. public_page=True quando a fonte já passou pelo build público."""
    config = LANGS[lang]
    translator = Translator(load_mapping(lang))
    parts = TOKEN_RE.split(html)
    out = []
    for part in parts:
        low = part[:8].lower()
        if low.startswith("<script"):
            out.append(translator.script(part))
        elif low.startswith("<style") or part.startswith("<!--"):
            out.append(part)
        elif part.startswith("<"):
            out.append(translator.tag(part))
        else:
            out.append(translator.text(part))
    result = "".join(out)
    # Ajustes de código exatos (ex.: feed do blog em inglês, datas, rótulos gerados por JS).
    for old, new in translator.replacements:
        if old not in result:
            translator.missing.append("scriptReplacement: " + old[:80])
        result = result.replace(old, new)

    # Idioma do documento e metadados sociais.
    result = re.sub(r'<html\b([^>]*)\blang="[^"]*"', rf'<html\1lang="{config["html_lang"]}"', result, count=1)
    result = re.sub(r'(<meta property="og:locale" content=")[^"]*(")', rf'\g<1>{config["og_locale"]}\2', result)
    result = result.replace(
        f'<meta property="og:url" content="{PUBLIC_BASE_URL}"',
        f'<meta property="og:url" content="{PUBLIC_BASE_URL}{lang}/"',
    )
    if public_page:
        result = re.sub(
            r'(<link\s+rel="canonical"\s+href=")[^"]*(")',
            rf"\g<1>{PUBLIC_BASE_URL}{lang}/\2",
            result,
            count=1,
        )
    else:
        result = re.sub(r'\s*<link\s+rel="canonical"[^>]*>', "", result, count=1)
        result = result.replace(
            "</head>",
            f'<link rel="canonical" href="{PUBLIC_BASE_URL}{lang}/">\n</head>',
            1,
        )
    for old, new in config["image_swaps"].items():
        result = result.replace(f'"{old}"', f'"{new}"')

    # Seletor de idioma: os links "EN" da home PT viram "PT" e apontam para a home PT.
    result = re.sub(
        r'href="en/index\.html" hreflang="en" lang="en"',
        f'href="{config["switch_href"]}" hreflang="pt-BR" lang="pt-BR"',
        result,
    )

    # Mesmos arquivos da home PT: <base> resolve assets, dados e links relativos.
    alternates = (
        f'<link rel="alternate" hreflang="pt-BR" href="{PUBLIC_BASE_URL}">\n'
        f'<link rel="alternate" hreflang="{lang}" href="{PUBLIC_BASE_URL}{lang}/">\n'
        f'<link rel="alternate" hreflang="x-default" href="{PUBLIC_BASE_URL}">'
    )
    head_open = re.search(r"<head\b[^>]*>", result, re.I)
    insert = (
        f"\n<!-- {GENERATED_MARKER}:{lang} · gerado por scripts_admin/build_english_home.py a partir de index.html; "
        f"edite a home PT e o mapa data/i18n/home.{lang}.json, não este arquivo -->\n"
        '<base href="../">\n' + alternates + "\n" + ANCHOR_SCRIPT + "\n"
    )
    result = result[: head_open.end()] + insert + result[head_open.end():]
    return result, translator


def add_alternates_to_portuguese(html: str, lang: str = "en") -> str:
    if f'hreflang="{lang}" href="{PUBLIC_BASE_URL}{lang}/"' in html:
        return html
    alternates = (
        f'<link rel="alternate" hreflang="pt-BR" href="{PUBLIC_BASE_URL}">\n'
        f'<link rel="alternate" hreflang="{lang}" href="{PUBLIC_BASE_URL}{lang}/">\n'
        f'<link rel="alternate" hreflang="x-default" href="{PUBLIC_BASE_URL}">\n'
    )
    return html.replace("</head>", alternates + "</head>", 1)


def coverage(translator: Translator) -> tuple[int, int]:
    missing = len(set(translator.missing))
    return len(translator.hits), missing


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--lang", default="en", choices=sorted(LANGS))
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--missing", action="store_true")
    args = parser.parse_args()

    source = (ROOT / "index.html").read_text(encoding="utf-8")
    html, translator = translate_home(source, args.lang)
    target = ROOT / args.lang / "index.html"
    hits, missing = coverage(translator)
    pct = 100 * hits / max(1, hits + missing)
    if args.missing:
        for item in sorted(set(translator.missing)):
            print("-", item[:160].replace("\n", " "))
    if args.check:
        current = target.read_text(encoding="utf-8") if target.exists() else ""
        if current != html:
            print(f"❌ {target.relative_to(ROOT)} desatualizado: rode scripts_admin/build_english_home.py")
            return 1
        if missing:
            print(f"❌ {missing} trecho(s) da home PT sem tradução em data/i18n/home.{args.lang}.json "
                  "(regra do site: toda mudança sai em PT e EN). Veja com --missing.")
            return 1
        print(f"✅ {target.relative_to(ROOT)} em dia · cobertura {pct:.1f}% ({missing} trecho(s) sem tradução)")
        return 0
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html, encoding="utf-8")
    print(f"🌐 {target.relative_to(ROOT)} gerado · {hits} trechos traduzidos · cobertura {pct:.1f}% · {missing} sem tradução")
    return 0


if __name__ == "__main__":
    sys.exit(main())
