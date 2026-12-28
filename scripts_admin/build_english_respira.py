#!/usr/bin/env python3
"""Gera as versões em inglês do RespiraCrit e do RespiraSense a partir das páginas em português.

As páginas PT são a fonte única: contas, estrutura e lógica saem idênticas. Só os trechos de texto
mudam, pelo mapa data/i18n/respira.en.json (chave = trecho exato em português). O mesmo trecho
recebe a mesma tradução no HTML e no JavaScript, então as opções dos menus continuam batendo com
as comparações do código. Trecho com cara de português fora do mapa faz o --check falhar.

Uso:
  python3 scripts_admin/build_english_respira.py            # regenera
  python3 scripts_admin/build_english_respira.py --check    # falha se algo estiver desatualizado
  python3 scripts_admin/build_english_respira.py --missing  # lista trechos sem tradução
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VENT = ROOT / "01_Modulos_Clinicos/Ventilacao_Mecanica"
MAPPING = ROOT / "data/i18n/respira.en.json"
PUBLIC = "https://aldenirfilho.github.io/aldenirmed89/01_Modulos_Clinicos/Ventilacao_Mecanica/"
# origem, destino, tipo
TARGETS = (
    ("respiracrit.html", "en/respiracrit.html", "html"),
    ("respirasense/index.html", "respirasense/en/index.html", "html"),
    ("respirasense/app.js", "respirasense/en/app.js", "js"),
    ("respirasense/pwa.js", "respirasense/en/pwa.js", "js"),
)

TAG_RE = re.compile(r"(<!--.*?-->|</?[a-zA-Z][^<>]*>)", re.S)
ATTR_RE = re.compile(r'(\s(?:title|aria-label|placeholder|alt|content|value)=")([^"]*)(")')
SCRIPT_RE = re.compile(r"(<script\b[^>]*>)(.*?)(</script\s*>)|(<style\b.*?</style\s*>)", re.S | re.I)
PORTUGUESE_RE = re.compile(
    r"[ãõçáéíóúâêôàÃÕÇÁÉÍÓÚÂÊÔ]|\b(?:de|da|do|das|dos|para|com|sem|por|uma|um|os|nas|nos|se|ou|que|quando|"
    r"aumentar|reduzir|manter|avaliar|alta|baixa|baixo|alto|altura|sexo|idade|peso|fluxo|atual|"
    r"grave|leve|sim|curva|alvo|dados|salvar|caso|modo)\b",
    re.I,
)
LETTER_RE = re.compile(r"[A-Za-zÀ-ÿ]")


class Translator:
    def __init__(self, mapping: dict[str, str]):
        self.mapping = mapping
        self.used: set[str] = set()
        self.seen: dict[str, None] = {}

    def segment(self, raw: str) -> str:
        """Traduz um trecho e preserva os espaços das pontas."""
        core = raw.strip()
        if not core or not LETTER_RE.search(core):
            return raw
        key = re.sub(r"\s+", " ", core)
        self.seen[key] = None
        if key not in self.mapping:
            return raw
        self.used.add(key)
        start = raw.index(core)
        return raw[:start] + self.mapping[key] + raw[start + len(core):]

    def markup(self, text: str) -> str:
        """Texto que pode conter tags HTML: traduz os nós de texto e os atributos visíveis."""
        out = []
        for part in TAG_RE.split(text):
            if part.startswith("<!--"):
                out.append(part)
            elif part.startswith("<") and TAG_RE.fullmatch(part):
                out.append(ATTR_RE.sub(lambda m: m[1] + self.segment(m[2]) + m[3], part))
            else:
                out.append(self.segment(part))
        return "".join(out)

    def script(self, code: str) -> str:
        """Percorre o JavaScript e traduz só o interior de strings e templates."""
        out: list[str] = []
        self._code(code, 0, out, nested=False)
        return "".join(out)

    def _code(self, code: str, i: int, out: list[str], nested: bool) -> int:
        depth, size, previous = 0, len(code), ""
        while i < size:
            char = code[i]
            if code.startswith("//", i):
                end = code.find("\n", i)
                end = size if end < 0 else end
            elif code.startswith("/*", i):
                end = code.index("*/", i) + 2
            elif char in "\"'":
                end = i + 1
                while code[end] != char:
                    end += 2 if code[end] == "\\" else 1
                end += 1
                text = self.markup(code[i + 1:end - 1])
                if text != code[i + 1:end - 1]:
                    text = re.sub(rf"(?<!\\){char}", "\\\\" + char, text) if "<" not in text else text
                out.append(char + text + char)
                i, previous = end, char
                continue
            elif char == "`":
                i, previous = self._template(code, i, out), char
                continue
            elif char == "/" and (previous in "(,=:[!&|?{};" or previous == ""):
                end, in_class = i + 1, False
                while code[end] != "/" or in_class:
                    if code[end] == "\\":
                        end += 1
                    elif code[end] in "[]":
                        in_class = code[end] == "["
                    end += 1
                end += 1
            else:
                if nested and char == "}" and depth == 0:
                    return i
                depth += (char == "{") - (char == "}")
                out.append(char)
                if not char.isspace():
                    previous = char
                i += 1
                continue
            out.append(code[i:end])
            i = end
        return i

    def _template(self, code: str, i: int, out: list[str]) -> int:
        """Template literal: as expressões ${…} viram marcadores para não quebrar as tags."""
        out_text, holes = [], []
        i += 1
        while code[i] != "`":
            if code.startswith("${", i):
                inner: list[str] = []
                i = self._code(code, i + 2, inner, nested=True) + 1
                holes.append("${" + "".join(inner) + "}")
                out_text.append(f"\ue000{len(holes) - 1}\ue001")
            elif code[i] == "\\":
                out_text.append(code[i:i + 2])
                i += 2
            else:
                out_text.append(code[i])
                i += 1
        text = "".join(out_text)
        # A chave do mapa mostra cada expressão como {0}, {1}… na ordem em que aparece no trecho.
        pieces = []
        for part in TAG_RE.split(text):
            if part.startswith("<") and TAG_RE.fullmatch(part):
                pieces.append(ATTR_RE.sub(lambda m: m[1] + self._holes(m[2]) + m[3], part))
            else:
                pieces.append(self._holes(part))
        text = "".join(pieces)
        text = re.sub("\ue000(\\d+)\ue001", lambda m: holes[int(m[1])], text)
        out.append("`" + text + "`")
        return i + 1

    def _holes(self, part: str) -> str:
        numbers = re.findall("\ue000(\\d+)\ue001", part)
        local = part
        for position, number in enumerate(numbers):
            local = local.replace(f"\ue000{number}\ue001", f"{{{position}}}", 1)
        translated = self.segment(local)
        return re.sub(r"\{(\d+)\}", lambda m: f"\ue000{numbers[int(m[1])]}\ue001", translated)

    def page(self, html: str) -> str:
        out, last = [], 0
        for match in SCRIPT_RE.finditer(html):
            out.append(self.markup(html[last:match.start()]))
            out.append(match[4] if match[4] else match[1] + self.script(match[2]) + match[3])
            last = match.end()
        out.append(self.markup(html[last:]))
        return "".join(out)


def finish_page(html: str, source: str, target: str) -> str:
    """Idioma, alternates, caminhos um nível acima e troca do seletor de idioma."""
    html = html.replace('<html lang="pt-BR">', '<html lang="en">', 1)
    html = re.sub(r'\s*<link rel="(?:canonical|alternate)"[^>]*>', "", html)
    head = (
        f"\n<!-- gerado por scripts_admin/build_english_respira.py a partir de {Path(source).name}; "
        "edite a página em português e data/i18n/respira.en.json -->\n"
        f'<link rel="canonical" href="{PUBLIC}{target.removesuffix("index.html")}">\n'
        f'<link rel="alternate" hreflang="pt-BR" href="{PUBLIC}{source.removesuffix("index.html")}">\n'
        f'<link rel="alternate" hreflang="en" href="{PUBLIC}{target.removesuffix("index.html")}">'
    )
    # Depois do charset, que precisa ficar nos primeiros 1024 bytes.
    html = re.sub(r'<meta charset="[^"]+"\s*/?>', lambda m: m[0] + head, html, count=1, flags=re.I)
    name = Path(source).name
    html = html.replace(
        f'href="en/{name}" hreflang="en" lang="en"', f'href="../{name}" hreflang="pt-BR" lang="pt-BR"'
    )
    local = {"app.js", "pwa.js", "manifest.webmanifest"}  # têm cópia própria em respirasense/en/
    english = {
        "vg70/index.html": "../vg70/en/index.html",
        "respirasense/index.html": "../respirasense/en/index.html",
        "../../index.html": "../../../en/index.html",
        "../../../index.html": "../../../../en/index.html",
    }

    def up(match: re.Match[str]) -> str:
        path = match[2]
        if path.startswith(("http", "#", "data:", "$", f"../{name}")) or path in local:
            return match[0]
        return match[1] + english.get(path, "../" + path.removeprefix("./")) + match[3]

    html = re.sub(r'(\s(?:href|src)=")([^"]+)(")', up, html)
    html = re.sub(r'srcset="[^"]+"', lambda m: m[0].replace("./assets/", "../assets/"), html)
    return html.replace("'vg70/index.html", "'../vg70/en/index.html").replace('"vg70/index.html', '"../vg70/en/index.html')


def build() -> tuple[dict[Path, str], Translator]:
    translator = Translator(json.loads(MAPPING.read_text(encoding="utf-8"))["text"] if MAPPING.is_file() else {})
    outputs = {}
    for source, target, kind in TARGETS:
        text = (VENT / source).read_text(encoding="utf-8")
        if kind == "html":
            result = finish_page(translator.page(text), source, target)
        else:
            result = (
                "/* Gerado por scripts_admin/build_english_respira.py. Edite o arquivo em português. */\n"
                + translator.script(text)
                .replace('"../vg70/index.html', '"../../vg70/en/index.html')
                .replace('"./sw.js"', '"../sw.js"')
            )
        outputs[VENT / target] = result
    return outputs, translator


def missing(translator: Translator) -> list[str]:
    return [key for key in translator.seen if key not in translator.mapping and PORTUGUESE_RE.search(key)]


def main() -> int:
    outputs, translator = build()
    untranslated = missing(translator)
    if "--missing" in sys.argv:
        print(json.dumps(untranslated, ensure_ascii=False, indent=1))
        return 0
    if "--check" in sys.argv:
        stale = [p for p, text in outputs.items() if not p.is_file() or p.read_text(encoding="utf-8") != text]
        for path in stale:
            print(f"❌ desatualizado: {path.relative_to(ROOT)}")
        for key in untranslated:
            print(f"❌ sem tradução: {key[:120]}")
        if not stale and not untranslated:
            print("✅ RespiraCrit e RespiraSense em inglês em dia")
        return 1 if stale or untranslated else 0
    for path, text in outputs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    unused = sorted(set(translator.mapping) - translator.used)
    print(f"🌐 {len(outputs)} arquivos gerados · {len(translator.used)} trechos · {len(untranslated)} sem tradução · {len(unused)} fora de uso")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
