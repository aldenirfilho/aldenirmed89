#!/usr/bin/env python3
"""Monta o artefato público AldenirMed89 a partir de uma allowlist explícita.

O builder falha se uma entrada obrigatória estiver ausente, nunca copia o
espelho legado ``public_site/`` e ignora staging privado, scripts de operação e
arquivos internos. A sanitização/validação final continua a cargo de
``publication_guard.py`` como defesa em profundidade.
"""

from __future__ import annotations

import argparse
import hashlib
import html as html_lib
import json
import posixpath
import re
import shutil
import stat
import sys
import unicodedata
import zipfile
from calendar import monthrange
from collections import Counter
from datetime import date
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from typing import NamedTuple
from urllib.parse import quote, urlsplit

try:
    from svg_safety import validate_svg_file
except ModuleNotFoundError:  # import via unittest/importlib a partir da raiz
    from scripts_admin.svg_safety import validate_svg_file

try:
    from editorial_gate import scan_file as scan_editorial_file
except ModuleNotFoundError:  # import via unittest/importlib a partir da raiz
    from scripts_admin.editorial_gate import scan_file as scan_editorial_file


REQUIRED = (
    "index.html",
    "404.html",
    "assets",
    "data",
    "01_UpDown_Hub",
    "02_Biblioteca_IA_Engine",
    "03_Calculadoras_E_Apps",
    "04_Ebooks_Intensiva_Clinica",
    "05_Midia_E_Feed",
    "07_Questoes_Comentadas",
    "08_Transcricoes",
    "09_POCUS_Hub",
    "10_DESAFIOS",
    "11_MNEMONICOS",
    "15_Radar_Cientifico",
    "16_Diretorio_Medico",
    "17_Portal_Vivo",
    "18_Centro_Tripulacao",
    "19_Integridade_Editorial",
    "20_Conheca_Aldenir",
    "21_Central_Ativacao",
    "22_Microparticulas_Ativas_ACRA",
    "24_Semiologia",
    "ecossistema",
    "01_Modulos_Clinicos",
    "en",
    "questoes",
    "apps",
    "desafios",
    "mnemonicos",
)

OPTIONAL = (
    "zh",
    "ar",
    "planos",
    "membros",
    ".nojekyll",
    "favicon.ico",
    "manifest.json",
    "manifest.webmanifest",
    "offline.html",
    "sw.js",
    "robots.txt",
    "sitemap.xml",
    "docs_usuario",
    "06_Infra_Site_E_Assets",
    "css",
    "js",
    "imagens",
    "admin",
    "03_Calculadoras_UTI",
    "05_Biblioteca_IA",
    "06_Card_Feed_Medico",
    "07_Estudos_Markdown",
    "13_RenalDose_Antimicrobianos",
    "14_SAPS3_Calculator",
    "02_Banco_Questoes_TEMI",
    "les-autoanticorpos",
    "respirasense-icu",
    "radar-biblico-3min",
    "jornal-360",
    "creditos-autor",
    "blog-plantao",
    "canal",
    "instalar",
    "compromisso",
    "mensagens-que-importam",
    "biblioteca",
    "updown",
    "calculadoras",
    "card-feed",
)

BLOCKED_SUFFIXES = (".bak", ".tmp", ".command", ".py", ".pyc", ".sh")
LIBRARY_ACERVO_PREFIX = "02_Biblioteca_IA_Engine/acervo/"
LIBRARY_ROOT_PREFIX = "02_Biblioteca_IA_Engine/"
LIBRARY_PREVIEW_INDEX = (
    "02_Biblioteca_IA_Engine/data/biblioteca_previews.json"
)
LIBRARY_PREVIEW_INDEX_VERSION = "library-previews-v5"
LIBRARY_PREVIEW_EXTENSIONS = {"docx", "pdf", "pages"}
LIBRARY_DIRECT_TEXT_EXTENSIONS = {"csv", "md", "markdown", "txt"}
PUBLIC_EMPTY_CANDIDATE_INDEXES = (
    "02_Biblioteca_IA_Engine/data/biblioteca_card_candidates.json",
    "02_Biblioteca_IA_Engine/data/biblioteca_temi_question_candidates.json",
    "05_Midia_E_Feed/data/cards_patch_biblioteca.json",
)
LIBRARY_PRIVATE_PARTS = {"juridico-financeiro", "_private", "inbox"}
CARD_PUBLIC_PREFIX = "05_Midia_E_Feed/assets/cards/public/"
CARD_PUBLIC_INDEX = "05_Midia_E_Feed/data/public.json"
CARD_ASSET_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".svg"}
NON_PUBLIC_ADMIN_NAMES = {".gitkeep"}
EDITORIAL_DATA_PREFIX = "data/editorial/"
EDITORIAL_PUBLIC_FILES = {
    "data/editorial/editorial-provenance.json",
}
PUBLIC_BUILD_EXCLUSIONS = frozenset(
    {
        "membros/README.md",
        "01_Modulos_Clinicos/Almanaque_ECG/module.manifest.json",
        "01_Modulos_Clinicos/Almanaque_ECG/data/visual-assets.json",
        "01_Modulos_Clinicos/Dermatologia_Critica/module.manifest.json",
        "01_UpDown_Hub/content/reumatologia/les-manifestacoes/metadata.json",
        "05_Midia_E_Feed/data/recovery_manifest.json",
    }
)
PUBLIC_DOWNLOADS = (
    "downloads/Antigravity-Consultas-macOS.zip",
    "downloads/Antigravity-Consultas-Windows.zip",
    "downloads/Antigravity-Consultas-iPhone-Icones.zip",
    "downloads/AldenirMed89-Identidade-Multiplataforma.zip",
    # Extensão Chrome FocusAI Reader 360X v8.0.0 (16/11/2026), SHA-256 conferido
    # com o pacote catalogado no Notion; inclui companion opcional para Mac.
    "downloads/FocusAI-Reader-360X-v8.0.0.zip",
    "downloads/SHA256SUMS.txt",
)
DOWNLOAD_ARCHIVE_LIMIT = 512
DOWNLOAD_UNCOMPRESSED_LIMIT = 64 * 1024 * 1024
PUBLIC_BRAND = "AldenirMed89"
PUBLIC_BASE_URL = "https://aldenirfilho.github.io/aldenirmed89/"
PUBLIC_REPOSITORY_URL = "https://github.com/aldenirfilho/aldenirmed89"
# Acesso aos sete anexos fornecidos em 11/09/2026 e autorizados para o site.
# Blobs deste commit conferidos por SHA-256; binários continuam fora do Pages.
LIBRARY_EXTERNAL_ORIGINAL_COMMIT = "7af0e0c680cd988952a7a886b8b2c8f856e69d41"
LIBRARY_EXTERNAL_ORIGINALS = {
    "acervo/infectologia/Doenca_de_Lemierre_Turbo_TEMI_TDAH_Friendly.docx": (
        "acervo-infectologia-doenca-de-lemierre-turbo-temi-tdah-friendly-docx",
        "330e3b9a008207116a8e89ff9d56f737638f31cace3e1612d4a0da6daaa02d11",
    ),
    "acervo/pocus-usg/Manual_Turbo_TEMI_POCUS_Bexiga_Conteudo_Vesical_Interativo.docx": (
        "acervo-pocus-usg-manual-turbo-temi-pocus-bexiga-conteudo-vesical-interativo-docx",
        "683bf55ef0a6353a141f3a0eb36fcb26eeaf8bfbb023ae157eab6ccbe8e033b9",
    ),
    "acervo/infectologia/Guia_Turbo_TEMI_360x_CRAB_Diagnostico_Stewardship.docx": (
        "acervo-infectologia-guia-turbo-temi-360x-crab-diagnostico-stewardship-docx",
        "f9e3b5d621448805a2d49820f4b5f429aa62c42c1e7b8ca99b324a0d5d534f5c",
    ),
    "acervo/disturbios-eletroliticos/Gasometria_I2_Modo_Turbo.docx": (
        "acervo-disturbios-eletroliticos-gasometria-i2-modo-turbo-docx",
        "1ac7df43a2f78a415a20de5a85d56043fe8e31f10173b58e1cef011debd2bb91",
    ),
    "acervo/endocrino-metabolico/Protocolo_Turbo_TEMI_Sindrome_de_Fahr_Hipocalcemia_360X.docx": (
        "acervo-endocrino-metabolico-protocolo-turbo-temi-sindrome-de-fahr-hipocalcemia-360x-docx",
        "363f3cc0b17bbd3eb5ac800ea216ce2f1c1b3811962238884a719eae40cdfd76",
    ),
    "acervo/clinica-medica/Turbo_TEMI_360X_Medicacoes_Cirurgia_Ortopedica.docx": (
        "acervo-clinica-medica-turbo-temi-360x-medicacoes-cirurgia-ortopedica-docx",
        "c40bbe380c09b7d41cf98da5ddd48bec766a8f92c4fd197c7d4fbe3df6ea5a1c",
    ),
    "acervo/neuro-uti/Encefalite_Paraneoplasica_Turbo_TEMI_360X.docx": (
        "acervo-neuro-uti-encefalite-paraneoplasica-turbo-temi-360x-docx",
        "7636e06b557f760dcee2f65f5eda3555666c4d06b416fea4d7798eb72e08fac1",
    ),
}
PUBLIC_PATH_PREFIX = "/aldenirmed89/"
LEGACY_BASE_URL = "https://aldenirfilho.github.io/antigravity-consultas/"
LEGACY_REPOSITORY_URL = "https://github.com/aldenirfilho/antigravity-consultas"
PUBLIC_HOST = "aldenirfilho.github.io"
ANALYTICS_CONFIG_PATH = "data/site-analytics.json"
CLINICAL_VALIDITY_PATH = "data/validade-clinica.json"
CLINICAL_VALIDITY_MARKER = "validade-clinica-360x"
PUBLIC_METADATA_MARKER = "antigravity-public-metadata:v1"
READING_MODES_MARKER = "antigravity-reading-modes:v1"
READING_MODES_SCRIPT = "assets/reading-modes/reading-modes.js"
# Documentos autorais com identidade, atribuição e metadados próprios. O HTML
# portátil incorpora seus recursos; a transformação alteraria aliases históricos
# e acrescentaria dependências externas ao arquivo oferecido para uso offline.
PUBLIC_DOCUMENT_TRANSFORM_EXCLUSIONS = frozenset(
    {
        "ecossistema/agentes-habilidades/index.html",
        "ecossistema/agentes-habilidades/downloads/Catalogo_Agentes_Habilidades_360X_2026.html",
    }
)
ANALYTICS_EXCLUDED_PREFIXES = (
    # Consulta e importação local do relatório sem contador de terceiros.
    "18_Centro_Tripulacao/painel-visitas.html",
    # Conta e assinatura: sem injeção de métricas nas telas autenticadas.
    "membros/",
    "02_Biblioteca_IA_Engine/previews/",
    # Consulta educacional autossuficiente: preserva CSP local e ausência de telemetria.
    "01_Modulos_Clinicos/Infectologia_Critica/resistencia-antimicrobianos/",
    "ecossistema/auditoria-uti/",
    "ecossistema/auditoria-religiosa-360/riqueza-e-vida.html",
)
PUBLIC_IDENTITY_TEXT_REPLACEMENTS = (
    ("ANTIGRAVITY CONSULTAS", "ALDENIRMED89"),
    ("Antigravity Consultas", PUBLIC_BRAND),
    ("ANTIGRAVITY", "ALDENIRMED89"),
    ("Antigravity", PUBLIC_BRAND),
)
PUBLIC_IDENTITY_PROTECTED_BLOCKS = re.compile(
    r"<(script|style|code|pre|textarea)\b[^>]*>.*?</\1\s*>",
    flags=re.IGNORECASE | re.DOTALL,
)
PUBLIC_IDENTITY_SAFE_ATTRIBUTES = re.compile(
    r"(?P<prefix>\b(?:alt|aria-label|title|content)\s*=\s*)"
    r"(?P<quote>[\"'])(?P<value>.*?)(?P=quote)",
    flags=re.IGNORECASE | re.DOTALL,
)


class LibraryPublicationPlan(NamedTuple):
    public_acervo_allowlist: frozenset[str]
    excluded_repository_paths: frozenset[str]
    blocked_source_paths: frozenset[str]
    blocked_document_ids: frozenset[str]
    preview_only_source_paths: frozenset[str]


def is_within(child: Path, parent: Path) -> bool:
    return child == parent or parent in child.parents


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_relative(value: str) -> str:
    """Compara paths em NFC sem depender da normalização do macOS/iCloud."""

    return unicodedata.normalize("NFC", value)


GITHUB_RAW_BASE = "https://github.com/aldenirfilho/aldenirmed89/raw/main/"
GITHUB_SERVED_DOWNLOADS = (
    "24_Semiologia/Abdominal/Semiologia_Abdominal_Atlas.zip",
    "24_Semiologia/Atlas/Semiologia_Cardiovascular_20_Imagens.zip",
    "24_Semiologia/Atlas/Semiologia_Neurologica_20_Imagens.zip",
)


def point_large_downloads_to_github(site: Path) -> int:
    """Troca links relativos dos downloads fora do artefato pela URL do GitHub."""

    names = {Path(item).name: item for item in GITHUB_SERVED_DOWNLOADS}
    pattern = re.compile(r'href="([^"#?]*?(' + "|".join(re.escape(n) for n in names) + r'))"')
    changed = 0
    for page in site.rglob("*.html"):
        html = page.read_text(encoding="utf-8")
        page_dir = page.parent.relative_to(site)

        def swap(match: re.Match) -> str:
            target = (page_dir / match.group(1)).as_posix()
            resolved = posixpath.normpath(target)
            if resolved not in GITHUB_SERVED_DOWNLOADS:
                return match.group(0)
            return f'href="{GITHUB_RAW_BASE}{resolved}"'

        updated = pattern.sub(swap, html)
        if updated != html:
            page.write_text(updated, encoding="utf-8")
            changed += 1
    return changed


def should_skip(root: Path, candidate: Path) -> bool:
    relative = candidate.relative_to(root).as_posix()
    normalized = relative.lower()
    name = candidate.name.lower()

    # Código de servidor é implantado no Supabase, nunca no GitHub Pages.
    if relative == "18_Centro_Tripulacao/supabase" or relative.startswith("18_Centro_Tripulacao/supabase/"):
        return True

    if candidate.is_symlink():
        return True
    # PDFs do Jornal Diário 360 ficam no repositório e são servidos pelo GitHub
    # (build_jornal_360.PDF_BASE), fora do artefato do Pages, para respeitar o
    # limite de 900 MiB sem apagar nenhuma edição (decisão do proprietário, 30/11/2026).
    if relative.startswith("jornal-360/edicoes/") and name.endswith(".pdf"):
        return True
    # ZIPs grandes do Atlas de Semiologia (~115 MiB) também baixam direto do
    # repositório (GITHUB_RAW_BASE); os links são reescritos no build por
    # point_large_downloads_to_github. Nada é apagado.
    if relative in GITHUB_SERVED_DOWNLOADS:
        return True
    # Cópias de conflito criadas por sincronização (ex.: ``index 2.html``)
    # não são fontes canônicas e podem carregar versões obsoletas ou privadas.
    if candidate.suffix and candidate.stem.endswith(" 2"):
        return True
    if (
        relative.startswith(CARD_PUBLIC_PREFIX)
        and candidate.suffix
        and re.search(r" [2-9]\d*$", candidate.stem)
    ):
        return True
    if any(part.lower() in {"inbox", "juridico-financeiro"} for part in candidate.parts):
        return True
    if name in {".ds_store", "thumbs.db", *NON_PUBLIC_ADMIN_NAMES} or name.endswith(BLOCKED_SUFFIXES):
        return True
    if any(part.lower() == "_private" for part in candidate.parts):
        return True
    if normalized.startswith(EDITORIAL_DATA_PREFIX) and relative not in EDITORIAL_PUBLIC_FILES:
        return True
    if "antigravity_repo_pack" in normalized:
        return True
    if "_privad" in name:
        return True
    if "prompt" in name and ("antigravity" in name or "rules" in name):
        return True
    if name.startswith("instrucoes-antigravity") or name.startswith("patch_"):
        return True
    if "antigravity" in name and "instruc" in name:
        return True
    return False


def load_library_acervo_allowlist(root: Path) -> set[str]:
    manifest_path = root / "02_Biblioteca_IA_Engine/data/biblioteca_documentos_manifest.json"
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError("Manifesto canônico da Biblioteca ausente ou inválido.") from exc

    allowlist: set[str] = set()
    for item in manifest.get("files", []):
        if not isinstance(item, dict) or not isinstance(item.get("path"), str):
            raise ValueError("Manifesto da Biblioteca contém entrada inválida.")
        relative = canonical_relative(f"02_Biblioteca_IA_Engine/{item['path']}")
        if not relative.startswith(LIBRARY_ACERVO_PREFIX) or relative in allowlist:
            raise ValueError(f"Caminho inválido ou duplicado no manifesto: {relative}")
        allowlist.add(relative)
    return allowlist


def _load_json_object(path: Path, label: str) -> dict:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"{label} ausente ou inválido.") from exc
    if not isinstance(payload, dict):
        raise ValueError(f"{label} precisa ser um objeto JSON.")
    return payload


def load_library_publication_plan(
    root: Path,
    manifest_allowlist: set[str],
) -> LibraryPublicationPlan:
    """Deriva a allowlist pública dos resultados fail-closed dos previews."""

    index = _load_json_object(root / LIBRARY_PREVIEW_INDEX, "Índice de previews")
    if index.get("version") != LIBRARY_PREVIEW_INDEX_VERSION:
        raise ValueError(
            "Índice de previews sem revisão editorial atual; execute "
            "scripts_admin/build_library_previews.py antes do builder público."
        )
    items = index.get("items")
    if not isinstance(items, list):
        raise ValueError("Índice de previews precisa conter a lista 'items'.")

    manifest = _load_json_object(
        root / "02_Biblioteca_IA_Engine/data/biblioteca_documentos_manifest.json",
        "Manifesto canônico da Biblioteca",
    )
    policy = _load_json_object(
        root / "data/editorial/policy.json",
        "Política editorial",
    )
    text_extensions = {
        str(value).casefold()
        for value in policy.get("scanning", {}).get("textExtensions", [])
        if isinstance(value, str)
    }
    manifest_by_source: dict[str, dict] = {}
    expected_preview_sources: set[str] = set()
    public_originals: set[str] = set()
    preview_only_sources: set[str] = set()
    blocked_sources: set[str] = set()
    blocked_ids: set[str] = set()
    excluded: set[str] = set()
    for record in manifest.get("files", []):
        if not isinstance(record, dict) or not isinstance(record.get("path"), str):
            raise ValueError("Manifesto canônico contém registro inválido.")
        source_path = canonical_relative(record["path"])
        manifest_by_source[source_path] = record
        extension = str(record.get("extension", "")).casefold()
        repository_path = canonical_relative(LIBRARY_ROOT_PREFIX + source_path)
        declared_sha = str(record.get("sourceSha256") or "").casefold()
        source_file = root / repository_path
        if (
            repository_path not in manifest_allowlist
            or source_file.is_symlink()
            or not source_file.is_file()
            or not re.fullmatch(r"[0-9a-f]{64}", declared_sha)
        ):
            raise ValueError(f"Fonte canônica inválida: {source_path}")
        if sha256_file(source_file) != declared_sha:
            raise ValueError(f"SHA-256 físico divergente: {source_path}")

        if extension in LIBRARY_PREVIEW_EXTENSIONS:
            expected_preview_sources.add(source_path)
            # Binários Office/PDF/Pages nunca integram o artefato público. Um
            # DOCX aprovado pode publicar apenas a prévia HTML auditada.
            excluded.add(repository_path)
            continue

        # Formatos sem preview só podem sair quando o próprio arquivo textual
        # pertence à allowlist do gate e não produz nenhum alerta crítico.
        directly_gateable = (
            extension in LIBRARY_DIRECT_TEXT_EXTENSIONS
            and f".{extension}" in text_extensions
        )
        direct_issues = (
            scan_editorial_file(
                root,
                source_file,
                policy,
                None,
                require_registration=False,
            )
            if directly_gateable
            else []
        )
        if not directly_gateable or direct_issues:
            blocked_sources.add(source_path)
            blocked_ids.add(str(record.get("id") or ""))
            excluded.add(repository_path)
        else:
            public_originals.add(repository_path)

    seen_sources: set[str] = set()
    seen_previews: set[str] = set()
    preview_pattern = re.compile(
        r"^previews/(?:docx|pdf|pages)-[0-9a-f]{20}\.html$"
    )
    risk_pattern = re.compile(r"^[A-Z][A-Z0-9_]{2,}$")

    for item in items:
        if not isinstance(item, dict):
            raise ValueError("Índice de previews contém registro inválido.")
        source_path = canonical_relative(str(item.get("sourcePath") or ""))
        preview_path = canonical_relative(str(item.get("previewPath") or ""))
        source_sha = str(item.get("sourceSha256") or "").casefold()
        preview_sha = str(item.get("previewSha256") or "").casefold()
        record = manifest_by_source.get(source_path)
        if (
            record is None
            or source_path in seen_sources
            or preview_path in seen_previews
            or not preview_pattern.fullmatch(preview_path)
            or source_sha != str(record.get("sourceSha256") or "").casefold()
            or not re.fullmatch(r"[0-9a-f]{64}", preview_sha)
        ):
            raise ValueError("Índice de previews diverge do manifesto canônico.")
        preview_file = root / LIBRARY_ROOT_PREFIX / preview_path
        if (
            preview_file.is_symlink()
            or not preview_file.is_file()
            or hashlib.sha256(preview_file.read_bytes()).hexdigest() != preview_sha
        ):
            raise ValueError(f"Preview ausente ou adulterado: {preview_path}")
        seen_sources.add(source_path)
        seen_previews.add(preview_path)

        status = str(item.get("status") or "").casefold()
        preview_format = str(item.get("previewFormat") or "").casefold()
        source_extension = str(record.get("extension") or "").casefold()
        identity_matches = str(item.get("documentId") or "") == str(
            record.get("id") or ""
        )
        explicitly_approved_preview = (
            identity_matches
            and source_extension == "docx"
            and preview_format == "docx"
            and status == "ready"
        )
        # PDFs e Pages permanecem bloqueados independentemente da prévia. Todo
        # formato, status ou identidade desconhecida/mismatched falha fechado.
        unsafe_preview = (
            source_extension in {"pdf", "pages"}
            or not explicitly_approved_preview
        )
        if not unsafe_preview:
            approved_html = preview_file.read_text(encoding="utf-8")
            if re.search(r"(?i)<a\b|href\s*=", approved_html):
                raise ValueError(
                    f"Preview DOCX aprovado contém link para original: {preview_path}"
                )
            preview_only_sources.add(source_path)
            continue
        if status == "review-blocked":
            risk_codes = item.get("riskCodes")
            if (
                not isinstance(risk_codes, list)
                or not risk_codes
                or risk_codes != sorted(set(risk_codes))
                or any(
                    not isinstance(code, str) or not risk_pattern.fullmatch(code)
                    for code in risk_codes
                )
            ):
                raise ValueError(f"Preview bloqueado sem riskCodes válidos: {preview_path}")
            placeholder = preview_file.read_text(encoding="utf-8")
            if re.search(r"(?i)<a\b|href\s*=", placeholder):
                raise ValueError(f"Placeholder bloqueado contém link: {preview_path}")
        blocked_sources.add(source_path)
        blocked_ids.add(str(record.get("id") or ""))
        excluded.add(canonical_relative(LIBRARY_ROOT_PREFIX + source_path))
        excluded.add(canonical_relative(LIBRARY_ROOT_PREFIX + preview_path))

    if seen_sources != expected_preview_sources:
        raise ValueError("Cobertura editorial dos previews está incompleta.")

    public_acervo = frozenset(manifest_allowlist & public_originals)
    return LibraryPublicationPlan(
        public_acervo_allowlist=public_acervo,
        excluded_repository_paths=frozenset(excluded),
        blocked_source_paths=frozenset(blocked_sources),
        blocked_document_ids=frozenset(value for value in blocked_ids if value),
        preview_only_source_paths=frozenset(preview_only_sources),
    )


def validate_library_acervo(root: Path, allowlist: set[str]) -> None:
    """Falha fechado se o acervo físico contém algo fora do manifesto."""

    acervo = root / "02_Biblioteca_IA_Engine/acervo"
    if not acervo.is_dir():
        raise ValueError("Diretório público da Biblioteca ausente.")

    physical: set[str] = set()
    for candidate in sorted(acervo.rglob("*")):
        relative_to_acervo = candidate.relative_to(acervo)
        if any(part.lower() in LIBRARY_PRIVATE_PARTS for part in relative_to_acervo.parts):
            continue
        if candidate.is_symlink():
            raise ValueError(f"Link simbólico não permitido no acervo: {candidate}")
        if not candidate.is_file() or candidate.name.lower() in NON_PUBLIC_ADMIN_NAMES:
            continue
        physical.add(canonical_relative(candidate.relative_to(root).as_posix()))

    unexpected = sorted(physical - allowlist)
    missing = sorted(allowlist - physical)
    blocked_allowlisted = sorted(
        relative for relative in allowlist if should_skip(root, root / relative)
    )
    if unexpected:
        raise ValueError(
            "Arquivo físico fora do manifesto da Biblioteca: " + ", ".join(unexpected[:3])
        )
    if missing:
        raise ValueError(
            "Arquivo do manifesto ausente no acervo da Biblioteca: " + ", ".join(missing[:3])
        )
    if blocked_allowlisted:
        raise ValueError(
            "Arquivo aprovado seria omitido pelo filtro público: "
            + ", ".join(blocked_allowlisted[:3])
        )


def _json_bytes(payload: object) -> bytes:
    return (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def _write_public_json(site: Path, relative: str, payload: object) -> None:
    destination = site / relative
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(_json_bytes(payload))


def sanitize_library_public_record(
    item: dict, preview_only_paths: set[str], path_key: str = "path"
) -> dict:
    record = dict(item)
    source_path = canonical_relative(str(record.get(path_key) or ""))
    preview_only = source_path in preview_only_paths
    record["publicationMode"] = "preview-only" if preview_only else "original-public"
    record["originalPublic"] = not preview_only
    record.pop("externalOriginalUrl", None)
    approved = LIBRARY_EXTERNAL_ORIGINALS.get(source_path)
    if approved is not None and preview_only:
        identity = str(record.get("documentId") or record.get("id") or "")
        if (identity, record.get("sourceSha256")) != approved:
            raise ValueError(f"Identidade do original externo divergente: {source_path}")
        record["externalOriginalUrl"] = (
            f"{PUBLIC_REPOSITORY_URL}/blob/{LIBRARY_EXTERNAL_ORIGINAL_COMMIT}/"
            + quote(LIBRARY_ROOT_PREFIX + source_path, safe="/")
        )
    return record


def write_public_library_metadata(
    root: Path,
    site: Path,
    plan: LibraryPublicationPlan,
) -> None:
    """Publica somente metadados que apontam para documentos liberados."""

    blocked_paths = set(plan.blocked_source_paths)
    blocked_ids = set(plan.blocked_document_ids)
    preview_only_paths = set(plan.preview_only_source_paths)

    def sanitize_record(item: dict, path_key: str = "path") -> dict:
        return sanitize_library_public_record(item, preview_only_paths, path_key)

    manifest_relative = (
        "02_Biblioteca_IA_Engine/data/biblioteca_documentos_manifest.json"
    )
    manifest = _load_json_object(root / manifest_relative, "Manifesto da Biblioteca")
    all_files = [
        item for item in manifest.get("files", []) if isinstance(item, dict)
    ]
    files = [
        sanitize_record(item)
        for item in all_files
        if item.get("path") not in blocked_paths
    ]
    manifest["files"] = files
    manifest["totalFiles"] = len(files)
    origin_counts = Counter(str(item.get("origin") or "") for item in files)
    for partition in manifest.get("partitions", []):
        if isinstance(partition, dict):
            extensions = {
                str(extension).casefold()
                for extension in partition.get("extensions", [])
                if isinstance(extension, str)
            }
            partition["count"] = sum(
                str(item.get("extension") or "").casefold() in extensions
                for item in files
            )
    for origin in manifest.get("origins", []):
        if isinstance(origin, dict):
            origin["count"] = origin_counts[str(origin.get("id") or "")]
    manifest_bytes = _json_bytes(manifest)
    manifest_destination = site / manifest_relative
    manifest_destination.parent.mkdir(parents=True, exist_ok=True)
    manifest_destination.write_bytes(manifest_bytes)

    for relative, list_key, count_key in (
        (
            "02_Biblioteca_IA_Engine/data/biblioteca_catalogo.json",
            "items",
            "totalFiles",
        ),
        (
            "02_Biblioteca_IA_Engine/data/biblioteca_inbox_manifest_auto.json",
            "files",
            "totalFiles",
        ),
    ):
        payload = _load_json_object(root / relative, Path(relative).name)
        records = [
            sanitize_record(item)
            for item in payload.get(list_key, [])
            if isinstance(item, dict) and item.get("path") not in blocked_paths
        ]
        payload[list_key] = records
        payload[count_key] = len(records)
        _write_public_json(site, relative, payload)

    previews_relative = LIBRARY_PREVIEW_INDEX
    previews = _load_json_object(root / previews_relative, "Índice de previews")
    preview_items = [
        sanitize_record(item, "sourcePath")
        for item in previews.get("items", [])
        if isinstance(item, dict)
        and item.get("status") != "review-blocked"
        and item.get("sourcePath") not in blocked_paths
    ]
    previews["items"] = preview_items
    previews["sourceManifestSha256"] = hashlib.sha256(manifest_bytes).hexdigest()
    previews["sourceManifestUpdatedAt"] = manifest.get("updatedAt")
    previews["manifestDocuments"] = len(files)
    previews["previewableDocuments"] = len(preview_items)
    previews["generatedPreviews"] = len(preview_items)
    previews["generatedByExtension"] = {
        extension: sum(
            item.get("previewFormat") == extension for item in preview_items
        )
        for extension in ("docx", "pages", "pdf")
    }
    ocr_items = [
        item
        for item in preview_items
        if item.get("previewFormat") == "pdf"
        and isinstance(item.get("stats"), dict)
        and bool(item["stats"].get("ocrRequired"))
    ]
    unique_ocr = {
        str(item.get("sourceSha256")): item["stats"] for item in ocr_items
    }
    previews["ocrRequiredDocuments"] = len(ocr_items)
    previews["ocrUniqueJobs"] = len(unique_ocr)
    previews["ocrReadyDocuments"] = sum(
        bool(item["stats"].get("ocrReady")) for item in ocr_items
    )
    previews["ocrFailedDocuments"] = sum(
        not bool(item["stats"].get("ocrReady")) for item in ocr_items
    )
    previews["ocrPages"] = sum(
        int(stats.get("ocrPages") or 0)
        for stats in unique_ocr.values()
        if bool(stats.get("ocrReady"))
    )
    _write_public_json(site, previews_relative, previews)

    brain_relative = (
        "02_Biblioteca_IA_Engine/data/biblioteca_brain_connections.json"
    )
    brain = _load_json_object(root / brain_relative, "Índice de conexões")
    removed_node_ids = {
        str(node.get("id"))
        for node in brain.get("nodes", [])
        if isinstance(node, dict)
        and (
            node.get("sourceId") in blocked_ids
            or str(node.get("path") or "").removeprefix(LIBRARY_ROOT_PREFIX)
            in blocked_paths
        )
    }
    nodes = [
        node
        for node in brain.get("nodes", [])
        if isinstance(node, dict) and str(node.get("id")) not in removed_node_ids
    ]
    edges = [
        edge
        for edge in brain.get("edges", [])
        if isinstance(edge, dict)
        and str(edge.get("from")) not in removed_node_ids
        and str(edge.get("to")) not in removed_node_ids
    ]
    brain["nodes"] = nodes
    brain["edges"] = edges
    brain["stats"] = {
        "themes": sum(node.get("type") == "theme" for node in nodes),
        "documents": sum(node.get("type") == "document" for node in nodes),
        "nodes": len(nodes),
        "edges": len(edges),
    }
    _write_public_json(site, brain_relative, brain)

    duplicates_relative = (
        "02_Biblioteca_IA_Engine/data/biblioteca_duplicados.json"
    )
    duplicates = _load_json_object(root / duplicates_relative, "Índice de duplicados")
    for key in ("exactDuplicates", "renditionFamilies"):
        groups = []
        for group in duplicates.get(key, []):
            if not isinstance(group, dict):
                continue
            remaining = [
                item
                for item in group.get("items", [])
                if isinstance(item, dict)
                and item.get("id") not in blocked_ids
                and item.get("path") not in blocked_paths
            ]
            if len(remaining) < 2:
                continue
            group["items"] = remaining
            group["count"] = len(remaining)
            if key == "renditionFamilies":
                group["extensions"] = sorted(
                    {
                        str(item.get("extension"))
                        for item in remaining
                        if item.get("extension")
                    }
                )
            groups.append(group)
        duplicates[key] = groups
    duplicates["summary"] = {
        "publicDocuments": len(files),
        "exactDuplicateGroups": len(duplicates.get("exactDuplicates", [])),
        "renditionFamilies": len(duplicates.get("renditionFamilies", [])),
    }
    _write_public_json(site, duplicates_relative, duplicates)

    # Estes três arquivos são filas de candidatos incompletos, não catálogos
    # homologados. A lista vazia preserva o schema/consumidores sem publicar
    # conteúdo derivado ainda não aprovado.
    for relative in PUBLIC_EMPTY_CANDIDATE_INDEXES:
        try:
            candidates = json.loads((root / relative).read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError(f"Índice derivado ausente ou inválido: {relative}") from exc
        if not isinstance(candidates, list):
            raise ValueError(f"Índice derivado precisa ser uma lista: {relative}")
        _write_public_json(site, relative, [])


def load_card_public_allowlist(root: Path) -> set[str]:
    index_path = root / CARD_PUBLIC_INDEX
    try:
        payload = json.loads(index_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError("Índice público dos cards ausente ou inválido.") from exc

    files = payload.get("files")
    if not isinstance(files, list):
        raise ValueError("Índice público dos cards precisa conter a lista 'files'.")

    allowlist: set[str] = set()
    for value in files:
        if not isinstance(value, str) or not value.strip() or "\\" in value:
            raise ValueError("Índice público dos cards contém caminho inválido.")
        relative_asset = PurePosixPath(value)
        if (
            relative_asset.is_absolute()
            or relative_asset.as_posix() != value
            or any(part in {"", ".", ".."} for part in relative_asset.parts)
            or relative_asset.suffix.casefold() not in CARD_ASSET_SUFFIXES
        ):
            raise ValueError(f"Asset público de card inseguro: {value!r}")
        relative = canonical_relative(CARD_PUBLIC_PREFIX + value)
        if relative in allowlist:
            raise ValueError(f"Asset público de card duplicado: {value}")
        allowlist.add(relative)
    return allowlist


def validate_card_public_assets(root: Path, allowlist: set[str]) -> list[str]:
    """Aceita cópias de conflito conhecidas, mas nunca as publica."""

    public_root = root / CARD_PUBLIC_PREFIX
    if not public_root.is_dir():
        raise ValueError("Diretório público dos cards ausente.")

    physical = {
        canonical_relative(path.relative_to(root).as_posix())
        for path in public_root.rglob("*")
        if path.is_file() and path.suffix.casefold() in CARD_ASSET_SUFFIXES
    }
    missing = sorted(allowlist - physical)
    if missing:
        raise ValueError("Asset aprovado de card ausente: " + ", ".join(missing[:3]))

    # Defesa em profundidade: mesmo que o builder seja executado sem o scanner
    # anterior, nenhum SVG ativo presente na allowlist chega ao artefato.
    for relative in sorted(allowlist):
        if PurePosixPath(relative).suffix.casefold() != ".svg":
            continue
        try:
            validate_svg_file(root / relative)
        except ValueError as exc:
            raise ValueError(f"SVG aprovado inseguro bloqueado ({relative}): {exc}") from exc

    conflicts: list[str] = []
    unexpected: list[str] = []
    for relative in sorted(physical - allowlist):
        candidate = PurePosixPath(relative)
        canonical_name = re.sub(
            r" [2-9]\d*(\.(?:png|jpe?g|webp|svg))$", r"\1", candidate.name, flags=re.IGNORECASE
        )
        canonical = candidate.with_name(canonical_name).as_posix()
        if canonical != relative and canonical in allowlist:
            conflicts.append(relative)
        else:
            unexpected.append(relative)
    if unexpected:
        raise ValueError(
            "Asset físico de card fora do índice público: " + ", ".join(unexpected[:3])
        )
    return conflicts


def validate_clinical_publication(root: Path) -> None:
    """Exige autorização explícita para publicar módulos ainda em revisão."""

    modules_root = root / "01_Modulos_Clinicos"
    for manifest_path in sorted(modules_root.rglob("module.manifest.json")):
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError(f"Manifesto clínico inválido: {manifest_path}") from exc

        status = str(manifest.get("status", "")).strip().casefold()
        if status in {"privado", "private", "rascunho", "revisar"}:
            raise ValueError(
                f"Módulo clínico não publicável ({status}): "
                f"{manifest_path.relative_to(root)}"
            )
        if status != "em-revisao-medica":
            continue

        publication = manifest.get("publication")
        explicit_preview = (
            isinstance(publication, dict)
            and publication.get("mode") == "public-preview"
            and publication.get("publicPreview") is True
            and publication.get("clinicalReviewOngoing") is True
        )
        index_path = manifest_path.parent / str(manifest.get("entrypoint", "index.html"))
        try:
            index_html = index_path.read_text(encoding="utf-8").casefold()
        except OSError as exc:
            raise ValueError(f"Entrypoint clínico ausente: {index_path}") from exc
        visible_review_notice = (
            "review-strip" in index_html
            and ("revisão médica" in index_html or "revisao medica" in index_html)
        )
        if not explicit_preview or not visible_review_notice:
            raise ValueError(
                "Módulo em revisão só pode sair como prévia pública explícita, "
                f"com aviso visível: {manifest_path.relative_to(root)}"
            )


def validate_public_downloads(root: Path) -> None:
    """Publica somente pacotes declarados, íntegros e sem membros inseguros."""

    downloads_root = root / "downloads"
    expected_names = {PurePosixPath(relative).name for relative in PUBLIC_DOWNLOADS}
    physical_names = {
        path.name for path in downloads_root.iterdir() if path.is_file()
    }
    unexpected = sorted(physical_names - expected_names)
    missing = sorted(expected_names - physical_names)
    if unexpected:
        raise ValueError(
            "Download fora da allowlist pública: " + ", ".join(unexpected)
        )
    if missing:
        raise ValueError("Download público ausente: " + ", ".join(missing))

    checksum_path = downloads_root / "SHA256SUMS.txt"
    checksums: dict[str, str] = {}
    for line_number, raw_line in enumerate(
        checksum_path.read_text(encoding="utf-8").splitlines(), start=1
    ):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        match = re.fullmatch(r"([0-9a-f]{64})  ([^/\\]+)", line)
        if not match:
            raise ValueError(
                f"Linha inválida em downloads/SHA256SUMS.txt:{line_number}"
            )
        digest, filename = match.groups()
        if filename in checksums:
            raise ValueError(f"Checksum duplicado para download: {filename}")
        checksums[filename] = digest

    archive_names = expected_names - {"SHA256SUMS.txt"}
    if set(checksums) != archive_names:
        raise ValueError("SHA256SUMS.txt não corresponde à allowlist de downloads.")

    for filename in sorted(archive_names):
        archive_path = downloads_root / filename
        digest = hashlib.sha256()
        with archive_path.open("rb") as package:
            for chunk in iter(lambda: package.read(1024 * 1024), b""):
                digest.update(chunk)
        if digest.hexdigest() != checksums[filename]:
            raise ValueError(f"Checksum divergente para download: {filename}")

        try:
            with zipfile.ZipFile(archive_path) as archive:
                members = archive.infolist()
                if not members or len(members) > DOWNLOAD_ARCHIVE_LIMIT:
                    raise ValueError(
                        f"Quantidade insegura de membros no ZIP: {filename}"
                    )
                total_size = 0
                for member in members:
                    member_path = PurePosixPath(member.filename)
                    total_size += member.file_size
                    if (
                        member.filename.startswith("/")
                        or "\\" in member.filename
                        or any(part in {"", ".", ".."} for part in member_path.parts)
                        or member.flag_bits & 0x1
                        or stat.S_ISLNK(member.external_attr >> 16)
                    ):
                        raise ValueError(
                            f"Membro inseguro em {filename}: {member.filename!r}"
                        )
                if total_size > DOWNLOAD_UNCOMPRESSED_LIMIT:
                    raise ValueError(f"ZIP público excede o limite: {filename}")
                damaged = archive.testzip()
                if damaged:
                    raise ValueError(
                        f"Membro corrompido em {filename}: {damaged}"
                    )
        except zipfile.BadZipFile as exc:
            raise ValueError(f"Download ZIP inválido: {filename}") from exc


def copy_entry(
    root: Path,
    site: Path,
    relative: str,
    library_allowlist: set[str],
    card_allowlist: set[str],
    dynamic_exclusions: frozenset[str] = frozenset(),
) -> None:
    canonical = canonical_relative(relative)
    if canonical in PUBLIC_BUILD_EXCLUSIONS or canonical in dynamic_exclusions:
        return

    source = root / relative
    destination = site / relative
    if should_skip(root, source):
        return

    if source.is_dir():
        destination.mkdir(parents=True, exist_ok=True)
        for child in sorted(source.iterdir(), key=lambda path: path.name.casefold()):
            if not should_skip(root, child):
                copy_entry(
                    root,
                    site,
                    child.relative_to(root).as_posix(),
                    library_allowlist,
                    card_allowlist,
                    dynamic_exclusions,
                )
    elif source.is_file():
        if canonical.startswith(LIBRARY_ACERVO_PREFIX) and canonical not in library_allowlist:
            raise ValueError(f"Arquivo da Biblioteca fora da allowlist: {relative}")
        if canonical.startswith(CARD_PUBLIC_PREFIX) and canonical not in card_allowlist:
            return
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)


def normalize_permissions(site: Path) -> None:
    for path in site.rglob("*"):
        mode = 0o755 if path.is_dir() else 0o644
        path.chmod(mode)


def replace_public_brand_text(value: str) -> str:
    """Troca somente rótulos públicos; identificadores legados ficam intactos."""

    for old, new in PUBLIC_IDENTITY_TEXT_REPLACEMENTS:
        value = value.replace(old, new)
    return value


def rebrand_public_html(html: str) -> str:
    """Atualiza texto/atributos visíveis sem tocar scripts, estilos ou caminhos."""

    def replace_safe_attribute(match: re.Match[str]) -> str:
        value = replace_public_brand_text(match.group("value"))
        return (
            f'{match.group("prefix")}{match.group("quote")}'
            f'{value}{match.group("quote")}'
        )

    def replace_unprotected(fragment: str) -> str:
        fragment = PUBLIC_IDENTITY_SAFE_ATTRIBUTES.sub(
            replace_safe_attribute,
            fragment,
        )
        return re.sub(
            r"(?<=>)([^<]+)(?=<)",
            lambda match: replace_public_brand_text(match.group(1)),
            fragment,
        )

    parts: list[str] = []
    cursor = 0
    for protected in PUBLIC_IDENTITY_PROTECTED_BLOCKS.finditer(html):
        parts.append(replace_unprotected(html[cursor : protected.start()]))
        parts.append(protected.group(0))
        cursor = protected.end()
    parts.append(replace_unprotected(html[cursor:]))
    return "".join(parts)


def migrate_public_identity(site: Path) -> int:
    """Aplica marca e endereço novos apenas ao HTML público renderizado."""

    updated = 0
    for html_path in sorted(site.rglob("*.html")):
        relative = PurePosixPath(html_path.relative_to(site).as_posix())
        if relative.as_posix() in PUBLIC_DOCUMENT_TRANSFORM_EXCLUSIONS:
            continue
        if any(
            relative.as_posix().startswith(prefix)
            for prefix in ANALYTICS_EXCLUDED_PREFIXES
        ):
            continue
        try:
            original = html_path.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError(
                f"HTML público sem codificação UTF-8: {relative.as_posix()}"
            ) from exc
        migrated = original.replace(LEGACY_BASE_URL, PUBLIC_BASE_URL)
        migrated = migrated.replace(LEGACY_REPOSITORY_URL, PUBLIC_REPOSITORY_URL)
        migrated = rebrand_public_html(migrated)
        if migrated != original:
            html_path.write_text(migrated, encoding="utf-8")
            updated += 1
    return updated


EDITORIAL_ATTRIBUTION_MARKER = "antigravity-editorial-attribution:v1"
EDITORIAL_ATTRIBUTION_EXCLUSIONS = frozenset(
    {
        "01_Modulos_Clinicos/Dermatologia_Critica/index.html",
    }
)


def closing_document_tag(html: str, tag: str) -> int | None:
    """Localiza o fechamento real, ignorando strings JavaScript e comentários."""
    class ClosingTagParser(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=False)
            self.document_closing_offset = None
            self.raw = []
            self.lines = [0]
            for match in re.finditer("\n", html):
                self.lines.append(match.end())

        def handle_starttag(self, name, attrs):
            if name in {"script", "style", "textarea", "title"}:
                self.raw.append(name)

        def handle_endtag(self, name):
            if self.raw:
                if name == self.raw[-1]:
                    self.raw.pop()
                return
            if name == tag:
                line, column = self.getpos()
                self.document_closing_offset = self.lines[line - 1] + column

    parser = ClosingTagParser()
    parser.feed(html)
    return parser.document_closing_offset


def inject_editorial_attribution(site: Path) -> int:
    """Acrescenta atribuição editorial discreta em todo HTML do artefato.

    A injeção acontece somente no artefato público. Assim, páginas antigas e
    módulos independentes recebem a mesma referência sem uma reescrita massiva
    dos arquivos-fonte. O bloco distingue a plataforma/curadoria das obras de
    terceiros e aponta para os dois canais de transparência.
    """

    updated = 0
    for html_path in sorted(site.rglob("*.html")):
        relative = html_path.relative_to(site)
        if relative.as_posix() in PUBLIC_DOCUMENT_TRANSFORM_EXCLUSIONS:
            continue
        # Prévias são verificadas por SHA-256 e precisam permanecer inertes.
        if relative.as_posix().startswith(LIBRARY_ROOT_PREFIX + "previews/"):
            continue
        if relative.as_posix() in EDITORIAL_ATTRIBUTION_EXCLUSIONS:
            continue
        try:
            html = html_path.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError(
                f"HTML público sem codificação UTF-8: {html_path.relative_to(site)}"
            ) from exc
        if EDITORIAL_ATTRIBUTION_MARKER in html:
            continue

        parent = relative.parent.as_posix()
        root_prefix = posixpath.relpath(".", start=parent or ".")
        if root_prefix == ".":
            root_prefix = ""
        else:
            root_prefix += "/"

        integrity_href = f"{root_prefix}19_Integridade_Editorial/"
        profile_href = f"{root_prefix}20_Conheca_Aldenir/"
        css_href = f"{root_prefix}assets/editorial-attribution.css"
        block = f"""
<!-- {EDITORIAL_ATTRIBUTION_MARKER} -->
<link rel="stylesheet" href="{css_href}">
<footer class="antigravity-editorial-attribution" data-editorial-attribution="ATV-ALD-360">
  <p class="antigravity-editorial-attribution__mark">ATV · TURBO TEMI · ALD 360</p>
  <p>
    Idealização da plataforma e responsabilidade editorial:
    <strong>Aldenir Rocha de Oliveira Filho</strong> · editor, criador,
    codificador, produtor, atualizador e patrocinador independente.
    <a href="{integrity_href}">Integridade editorial</a> ·
    <a href="{profile_href}">Conheça o idealizador</a>
  </p>
  <p class="antigravity-editorial-attribution__scope">
    A atribuição refere-se à plataforma e à curadoria original; fontes,
    marcas e obras de terceiros permanecem creditadas aos respectivos titulares.
  </p>
</footer>"""
        closing_body = closing_document_tag(html, "body")
        if closing_body is not None:
            html = html[: closing_body] + block + "\n" + html[closing_body :]
        else:
            html = html.rstrip() + "\n" + block + "\n"
        html_path.write_text(html, encoding="utf-8")
        updated += 1
    return updated


def clinical_validity_text(page: dict, months_by_type: dict, today: date) -> str:
    """Texto do aviso de validade. Sem data, revisor e fonte, não há validade."""

    if not (page.get("revisado_em") and page.get("revisor") and page.get("fonte")):
        return "Sem revisão médica registrada. Confira dose e conduta na diretriz vigente."
    reviewed = date.fromisoformat(page["revisado_em"])
    if reviewed > today:
        raise ValueError(f"Revisão clínica com data futura: {page['path']}")
    months = reviewed.month - 1 + months_by_type[page["tipo"]]
    year, month = reviewed.year + months // 12, months % 12 + 1
    until = date(year, month, min(reviewed.day, monthrange(year, month)[1]))
    if until < today:
        return f"Revisão vencida em {until:%d/%m/%Y}. Confira na diretriz vigente."
    return f"Revisão médica de {reviewed:%d/%m/%Y}, válida até {until:%d/%m/%Y}."


def inject_clinical_validity(root: Path, site: Path, today: date | None = None) -> int:
    """Mostra, no topo das páginas clínicas registradas, a validade da revisão.

    A injeção acontece somente no artefato público. O registro mora em
    ``data/validade-clinica.json`` e só o médico responsável preenche a revisão.
    """

    registry_path = root / CLINICAL_VALIDITY_PATH
    if not registry_path.is_file():
        return 0
    registry = _load_json_object(registry_path, "Registro de validade clínica")
    updated = 0
    for page in registry["paginas"]:
        html_path = site / page["path"]
        if not html_path.is_file():
            continue
        html = html_path.read_text(encoding="utf-8")
        if CLINICAL_VALIDITY_MARKER in html:
            continue
        opening = re.search(r"<body\b[^>]*>", html, re.IGNORECASE)
        if opening is None:
            raise ValueError(f"Página clínica sem <body>: {page['path']}")
        prefix = posixpath.relpath(".", start=posixpath.dirname(page["path"]) or ".")
        text = clinical_validity_text(page, registry["meses_de_validade"], today or date.today())
        block = (
            f'\n<link rel="stylesheet" href="{prefix}/assets/clinical-validity.css">'
            f'\n<aside class="{CLINICAL_VALIDITY_MARKER}" aria-label="Validade clínica">⏳ {html_lib.escape(text)} '
            f'<a href="{html_lib.escape(registry["painel"])}">Ver a fila de revisão</a></aside>'
        )
        html_path.write_text(html[: opening.end()] + block + html[opening.end() :], encoding="utf-8")
        updated += 1
    return updated


def load_site_analytics_config(root: Path) -> dict:
    """Valida a configuração pública sem aceitar credenciais ou URLs arbitrárias."""

    config = _load_json_object(
        root / ANALYTICS_CONFIG_PATH,
        "Configuração pública de métricas",
    )
    if config.get("schemaVersion") != "antigravity-analytics-v1":
        raise ValueError("Configuração pública de métricas com versão inválida.")
    if config.get("provider") != "goatcounter":
        raise ValueError("Provedor público de métricas não homologado.")
    if not isinstance(config.get("enabled"), bool):
        raise ValueError("Campo enabled das métricas precisa ser booleano.")
    if not isinstance(config.get("visitorCounterEnabled"), bool):
        raise ValueError(
            "Campo visitorCounterEnabled das métricas precisa ser booleano."
        )
    if config.get("publicHost") != PUBLIC_HOST:
        raise ValueError("Host público das métricas não corresponde ao site oficial.")
    if config.get("publicPathPrefix") != PUBLIC_PATH_PREFIX:
        raise ValueError("Prefixo público das métricas não corresponde ao GitHub Pages.")

    site_code = config.get("siteCode")
    if not isinstance(site_code, str) or (
        site_code and re.fullmatch(r"[a-z0-9][a-z0-9-]{0,62}[a-z0-9]", site_code) is None
    ):
        raise ValueError("Código público GoatCounter ausente ou inválido.")
    if config["enabled"] and not site_code:
        raise ValueError("Métricas ativas exigem um código público GoatCounter.")

    routes = config.get("routes")
    if not isinstance(routes, list) or not routes:
        raise ValueError("Configuração de métricas precisa declarar rotas públicas.")
    seen: set[str] = set()
    for route in routes:
        if not isinstance(route, dict):
            raise ValueError("Rota de métrica precisa ser um objeto.")
        path = route.get("path")
        label = route.get("label")
        if (
            not isinstance(path, str)
            or not path
            or path.startswith(("/", "http://", "https://"))
            or "\\" in path
            or any(part in {"", ".", ".."} for part in PurePosixPath(path).parts)
            or path in seen
            or not isinstance(label, str)
            or not label.strip()
        ):
            raise ValueError("Rota pública inválida na configuração de métricas.")
        seen.add(path)
    return config


def canonical_url_for_html(relative: PurePosixPath) -> str:
    """Converte o caminho do artefato na URL pública preferencial."""

    path = relative.as_posix()
    if path == "index.html":
        return PUBLIC_BASE_URL
    if path.endswith("/index.html"):
        path = path[: -len("index.html")]
    return PUBLIC_BASE_URL + quote(path, safe="/:-._~")


def validate_goatcounter_csp(html: str, site_code: str, relative: PurePosixPath) -> None:
    """Falha fechado: CSP externa só pode ser alterada em revisão explícita."""

    head_match = re.search(
        r"<head\b[^>]*>(.*?)</head\s*>",
        html,
        flags=re.IGNORECASE | re.DOTALL,
    )
    head = head_match.group(1) if head_match else html
    match = re.search(
        r'<meta\s+http-equiv=["\']Content-Security-Policy["\']\s+content=["\'](.*?)["\']\s*/?>',
        head,
        flags=re.IGNORECASE,
    )
    if not match:
        return
    content = match.group(1)
    endpoint = f"https://{site_code}.goatcounter.com"
    required = {
        "script-src": "https://gc.zgo.at",
        "connect-src": endpoint,
        "img-src": endpoint,
    }
    compatible = True
    for directive, source in required.items():
        directive_match = re.search(
            rf"(?:^|;)\s*{re.escape(directive)}\s+([^;]*)",
            content,
        )
        values = directive_match.group(1).split() if directive_match else []
        if source not in values or "'none'" in values:
            compatible = False
            break
    if not compatible:
        raise ValueError(
            "Métricas ativas bloqueadas pela CSP de "
            f"{relative.as_posix()}; autorize apenas os endpoints GoatCounter "
            "em uma revisão de segurança separada."
        )


def restore_original_brand_metadata(html: str, relative: PurePosixPath, root_prefix: str) -> str:
    """Version global brand URLs in head only, preserving independent app icons."""
    match = re.search(r'<head\b[^>]*>(.*?)</head\s*>', html, re.I | re.S)
    if not match:
        return html
    folder = 'assets/icons/360x-v1/'
    aliases = {
        'favicon.ico': 'favicon.ico',
        'assets/img/logo.png': 'icon-192.png',
        'assets/icons/apple-touch-icon.png': 'apple-touch-icon-180.png',
        **{f'assets/icons/antigravity-consultas-{n}.png': f'icon-{n}.png' for n in (32, 64, 192, 512, 1024)},
        **{f'assets/icons/ios/apple-touch-icon-{n}.png': f'apple-touch-icon-{n}.png' for n in (120, 152, 167, 180, 1024)},
        # Pacote aeroespacial anterior: páginas que ainda o citam recebem o emblema 360X no site público.
        'assets/icons/aerospace-v2/favicon.ico': 'favicon.ico',
        **{f'assets/icons/aerospace-v2/icon-{n}.png': f'icon-{n}.png' for n in (32, 64, 192, 512, 1024)},
        **{f'assets/icons/aerospace-v2/apple-touch-icon-{n}.png': f'apple-touch-icon-{n}.png' for n in (120, 152, 167, 180, 1024)},
    }
    seen = set()

    def update_tag(tag_match):
        tag = tag_match.group()
        if not tag.lower().startswith('<link'):
            return tag
        rel = re.search(r'\brel\s*=\s*([\"\'])(.*?)\1', tag, re.I)
        if not rel:
            return tag
        kind = rel.group(2).lower().split()
        if not ({'icon', 'apple-touch-icon', 'apple-touch-icon-precomposed'} & set(kind)):
            return tag
        seen.add('apple' if any(value.startswith('apple-touch-icon') for value in kind) else 'icon')
        href = re.search(r'\bhref\s*=\s*([\"\'])(.*?)\1', tag, re.I)
        if not href:
            return tag
        url = urlsplit(html_lib.unescape(href.group(2)))
        if url.scheme or url.netloc or url.path.startswith('/'):
            seen.add('custom')
            return tag
        path = posixpath.normpath(posixpath.join(relative.parent.as_posix(), url.path))
        if path not in aliases:
            if not path.startswith(folder):
                seen.add('custom')
            return tag
        return tag[:href.start(2)] + root_prefix + folder + aliases[path] + tag[href.end(2):]

    # Consume script/style/comment blocks whole so code examples are never rewritten.
    head = re.sub(r'<script\b[^>]*>.*?</script\s*>|<style\b[^>]*>.*?</style\s*>|<!--.*?-->|<link\b[^>]*>',
                  update_tag, match.group(1), flags=re.I | re.S)
    additions = []
    if 'icon' not in seen and 'custom' not in seen:
        additions.append(f'<link rel="icon" type="image/png" sizes="32x32" href="{root_prefix}{folder}icon-32.png">')
    if 'apple' not in seen and 'custom' not in seen:
        additions.append(f'<link rel="apple-touch-icon" sizes="180x180" href="{root_prefix}{folder}apple-touch-icon-180.png">')
    for attribute, name in (('property', 'og:image'), ('name', 'twitter:image')):
        if not re.search(rf'<meta\b[^>]*\b{attribute}\s*=\s*[\"\']{name}[\"\']', head, re.I):
            additions.append(f'<meta {attribute}="{name}" content="{PUBLIC_BASE_URL}{folder}social-card.png">')
    head += '\n' + '\n'.join(additions) + '\n'
    return html[:match.start(1)] + head + html[match.end(1):]


def inject_public_metadata(site: Path, analytics: dict) -> int:
    """Injeta canonical e o carregador local de métricas em todo HTML público."""

    updated = 0
    enabled = analytics["enabled"]
    site_code = analytics["siteCode"]
    counter_enabled = analytics["visitorCounterEnabled"]
    for html_path in sorted(site.rglob("*.html")):
        relative = PurePosixPath(html_path.relative_to(site).as_posix())
        if relative.as_posix() in PUBLIC_DOCUMENT_TRANSFORM_EXCLUSIONS:
            continue
        # O índice já contém o hash final; nem canonical deve alterar a prévia.
        if relative.as_posix().startswith(LIBRARY_ROOT_PREFIX + "previews/"):
            continue
        analytics_allowed = not any(
            relative.as_posix().startswith(prefix)
            for prefix in ANALYTICS_EXCLUDED_PREFIXES
        )
        try:
            html = html_path.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError(
                f"HTML público sem codificação UTF-8: {relative.as_posix()}"
            ) from exc
        if PUBLIC_METADATA_MARKER in html:
            continue

        parent = relative.parent.as_posix()
        root_prefix = posixpath.relpath(".", start=parent or ".")
        root_prefix = "" if root_prefix == "." else root_prefix + "/"
        if analytics_allowed:
            html = restore_original_brand_metadata(html, relative, root_prefix)
        identity_css_href = f"{root_prefix}assets/aldenirmed89-mystic.css"
        css_href = f"{root_prefix}assets/site-analytics.css"
        js_src = f"{root_prefix}assets/site-analytics.js"
        config_href = f"{root_prefix}{ANALYTICS_CONFIG_PATH}"

        head_lines = [f"<!-- {PUBLIC_METADATA_MARKER} -->"]
        if relative.as_posix() == "404.html":
            head_lines.append('<meta name="robots" content="noindex,follow">')
        elif re.search(r'<link\s+rel=["\']canonical["\']', html, flags=re.IGNORECASE) is None:
            canonical = html_lib.escape(canonical_url_for_html(relative), quote=True)
            head_lines.append(f'<link rel="canonical" href="{canonical}">')
        if analytics_allowed:
            head_lines.append(f'<link rel="stylesheet" href="{identity_css_href}">')
            head_lines.append(f'<link rel="stylesheet" href="{css_href}">')
        if analytics_allowed:
            head_lines.append(f'<link rel="alternate" type="application/atom+xml" title="AldenirMed 360X" href="{root_prefix}18_Centro_Tripulacao/feeds/todos.xml">')
        head_block = "\n".join(head_lines)
        closing_head = closing_document_tag(html, "head")
        if closing_head is not None:
            html = html[: closing_head] + head_block + "\n" + html[closing_head :]
        else:
            html = head_block + "\n" + html

        if analytics_allowed:
            body_blocks = [
                '<div class="aldenirmed89-cosmos" aria-hidden="true"></div>'
            ]
            body_blocks.append(
                f'<script defer src="{js_src}" data-antigravity-analytics '
                f'data-enabled="{str(enabled).lower()}" '
                f'data-counter-enabled="{str(counter_enabled).lower()}" '
                f'data-site-code="{html_lib.escape(site_code, quote=True)}" '
                f'data-public-host="{PUBLIC_HOST}" '
                f'data-daily-event="am360x-navegador-dia-v1" '
                f'data-config="{config_href}"></script>'
            )
            if enabled and relative.as_posix() != "404.html":
                body_blocks.append(f'<script defer src="{root_prefix}assets/daily-reach.js"></script>')
            if relative.as_posix() != "18_Centro_Tripulacao/index.html":
                body_blocks.append(f'<script defer src="{root_prefix}18_Centro_Tripulacao/assets/associacao.js"></script>')
            body_block = "\n".join(body_blocks)
            closing_body = closing_document_tag(html, "body")
            if closing_body is not None:
                html = (
                    html[: closing_body]
                    + body_block
                    + "\n"
                    + html[closing_body :]
                )
            else:
                html = html.rstrip() + "\n" + body_block + "\n"

        if enabled and analytics_allowed:
            validate_goatcounter_csp(html, site_code, relative)
        html_path.write_text(html, encoding="utf-8")
        updated += 1
    return updated


def csp_blocks_self_scripts(html: str) -> bool:
    """Verdadeiro quando a CSP real da página não aceita scripts do próprio site.

    Usa o parser HTML para ler só as <meta> do documento: modelos de CSP
    guardados em strings JavaScript (prévias geradas no navegador) não contam.
    """

    class CspParser(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.policies: list[str] = []

        def handle_starttag(self, name, attrs):
            if name != "meta":
                return
            values = {key.casefold(): value or "" for key, value in attrs}
            if values.get("http-equiv", "").casefold() == "content-security-policy":
                self.policies.append(values.get("content", ""))

    parser = CspParser()
    parser.feed(html)
    for policy in parser.policies:
        directives = {}
        for part in policy.replace("\\'", "'").split(";"):
            tokens = part.split()
            if tokens:
                directives[tokens[0].casefold()] = tokens[1:]
        sources = directives.get("script-src", directives.get("default-src"))
        if sources is not None and "'self'" not in sources:
            return True
    return False


def inject_reading_modes(site: Path) -> int:
    """Carrega o seletor global de leitura (OpenDyslexic, Códice, Pergaminho).

    Como a atribuição editorial, a injeção acontece só no artefato público:
    um único script no <head> de cada página aplica a preferência salva
    antes da primeira pintura e cria o botão "Aa". Prévias com hash e
    páginas cuja CSP não aceita scripts do próprio site ficam intactas.
    """

    updated = 0
    for html_path in sorted(site.rglob("*.html")):
        relative = html_path.relative_to(site).as_posix()
        if relative in PUBLIC_DOCUMENT_TRANSFORM_EXCLUSIONS:
            continue
        if relative.startswith(LIBRARY_ROOT_PREFIX + "previews/"):
            continue
        try:
            html = html_path.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError(f"HTML público sem codificação UTF-8: {relative}") from exc
        if READING_MODES_MARKER in html or READING_MODES_SCRIPT in html:
            continue
        if csp_blocks_self_scripts(html):
            continue

        parent = PurePosixPath(relative).parent.as_posix()
        root_prefix = posixpath.relpath(".", start=parent or ".")
        root_prefix = "" if root_prefix == "." else root_prefix + "/"
        block = (
            f"<!-- {READING_MODES_MARKER} -->\n"
            f'<script src="{root_prefix}{READING_MODES_SCRIPT}" data-reading-modes></script>'
        )
        closing_head = closing_document_tag(html, "head")
        if closing_head is not None:
            html = html[:closing_head] + block + "\n" + html[closing_head:]
        else:
            closing_body = closing_document_tag(html, "body")
            if closing_body is None:
                continue
            html = html[:closing_body] + block + "\n" + html[closing_body:]
        html_path.write_text(html, encoding="utf-8")
        updated += 1
    return updated


SITE_FLOW_MARKER = "aldenirmed-360x-site-flow:v1"
SITE_FLOW_STYLE = "assets/site-flow/site-flow.css"
SITE_FLOW_SCRIPT = "assets/site-flow/site-flow.js"
SITE_FLOW_HOMES = frozenset({"index.html", "en/index.html"})
# Apps instaláveis e fragmentos: tela própria, sem barra de volta.
SITE_FLOW_TRAIL_EXCLUDED = (
    "apps/",
    "jornal-360/app/",
    "01_Modulos_Clinicos/Ventilacao_Mecanica/respirasense/",
)
# Seção de origem mostrada na barra, do prefixo mais específico ao mais geral.
SITE_FLOW_SECTIONS = (
    ("jornal-360/", "Jornal 360", "jornal-360/index.html"),
    ("01_UpDown_Hub/", "UpDown Hub", "01_UpDown_Hub/index.html"),
    ("03_Calculadoras_E_Apps/", "Calculadoras UTI", "03_Calculadoras_E_Apps/index.html"),
    ("24_Semiologia/", "Semiologia", "24_Semiologia/index.html"),
    ("les-autoanticorpos/", "LES: autoanticorpos", "les-autoanticorpos/index.html"),
    ("questoes/", "Banco de questões", "questoes/index.html"),
    ("02_Banco_Questoes_TEMI/", "Banco de questões", "questoes/index.html"),
    ("02_Biblioteca_IA_Engine/", "Biblioteca", "02_Biblioteca_IA_Engine/index.html"),
    ("01_Modulos_Clinicos/", "Módulos clínicos", "index.html#modulos"),
    ("ecossistema/", "Universo 360X", "ecossistema/index.html"),
)
# Páginas com medidas próprias que não cabiam no celular (ver site-flow.css).
SITE_FLOW_FIT = (
    ("jornal-360/leitura/", "jornal"),
    ("les-autoanticorpos/les-escada-terapeutica.html", "les"),
    ("les-autoanticorpos/les-fluxograma-eular-acr-2019.html", "les"),
    ("les-autoanticorpos/les-anticorpos-mapa-visual.html", "les"),
    ("01_UpDown_Hub/content/intensiva/cad-dashboard.html", "cad"),
    ("01_UpDown_Hub/VASCULITES/", "vasculites"),
    ("03_Calculadoras_E_Apps/vasculites-decision/", "vasculites"),
)


def links_to_home(html: str, relative: str) -> bool:
    """Diz se a página já tem um link estático para a home."""

    base = posixpath.dirname(relative)
    home_url = PUBLIC_BASE_URL.rstrip("/")
    for href in re.findall(r"<a\b[^>]*?\bhref\s*=\s*[\"']([^\"']+)", html, re.I):
        href = href.split("#", 1)[0].split("?", 1)[0].strip()
        if not href:
            continue
        if href.startswith(home_url):
            target = href[len(home_url):].strip("/")
        elif re.match(r"[a-z][a-z0-9+.-]*:|/", href, re.I):
            continue
        else:
            target = posixpath.normpath(posixpath.join(base, href))
        if target in {"", ".", "index.html"}:
            return True
    return False


def site_flow_trail(relative: str, root_prefix: str) -> str:
    links = [("← AldenirMed 360X", "index.html")]
    for prefix, label, target in SITE_FLOW_SECTIONS:
        if relative.startswith(prefix):
            if target != relative:
                links.append((label, target))
            break
    links.append(("Mapa do site", "mapa-do-site.html"))
    fit = next((name for prefix, name in SITE_FLOW_FIT if relative.startswith(prefix)), "")
    attribute = f' data-sf-fit="{fit}"' if fit else ""
    anchors = "".join(
        f'<a href="{root_prefix}{target}">{label}</a>' for label, target in links
    )
    return f'<nav class="sf-trail" aria-label="Voltar ao site"{attribute}>{anchors}</nav>'


def inject_site_flow(site: Path) -> tuple[int, int]:
    """Dá continuidade às páginas internas, só no artefato público.

    Toda página recebe a chegada correta nos links com # e o ajuste de largura
    no celular. As que não tinham como voltar à home ganham uma barra com a
    seção de origem. Os arquivos de conteúdo do repositório não mudam.
    """

    updated = trails = 0
    for html_path in sorted(site.rglob("*.html")):
        relative = html_path.relative_to(site).as_posix()
        if relative in PUBLIC_DOCUMENT_TRANSFORM_EXCLUSIONS or relative in SITE_FLOW_HOMES:
            continue
        if relative.startswith(LIBRARY_ROOT_PREFIX + "previews/"):
            continue
        html = html_path.read_text(encoding="utf-8")
        if SITE_FLOW_MARKER in html or csp_blocks_self_scripts(html):
            continue
        closing_head = closing_document_tag(html, "head")
        if closing_head is None:
            continue
        root_prefix = posixpath.relpath(".", start=posixpath.dirname(relative) or ".")
        root_prefix = "" if root_prefix == "." else root_prefix + "/"
        block = (
            f"<!-- {SITE_FLOW_MARKER} -->\n"
            f'<link rel="stylesheet" href="{root_prefix}{SITE_FLOW_STYLE}">\n'
            f'<script src="{root_prefix}{SITE_FLOW_SCRIPT}" defer></script>\n'
        )
        wants_trail = not (
            relative.startswith(SITE_FLOW_TRAIL_EXCLUDED)
            or relative.endswith("offline.html")
            or links_to_home(html, relative)
        )
        html = html[:closing_head] + block + html[closing_head:]
        if wants_trail:
            opening_body = re.compile(r"<body\b[^>]*>", re.I).search(html, closing_head + len(block))
            if opening_body:
                trail = site_flow_trail(relative, root_prefix)
                html = html[: opening_body.end()] + "\n" + trail + html[opening_body.end():]
                trails += 1
        html_path.write_text(html, encoding="utf-8")
        updated += 1
    return updated, trails


def write_translated_homes(site: Path) -> str:
    """Regera site/<idioma>/index.html a partir da home PT já montada.

    Roda depois de todas as injeções (atribuição, métricas, modos de leitura),
    para a versão traduzida herdar exatamente a mesma página publicada; o
    <base href="../"> faz os caminhos relativos apontarem para os mesmos arquivos.
    """
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from build_english_home import LANGS, add_alternates_to_portuguese, coverage, translate_home

    home = site / "index.html"
    source = home.read_text(encoding="utf-8")
    report = []
    for lang in sorted(LANGS):
        html, translator = translate_home(source, lang, public_page=True)
        target = site / lang / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8")
        hits, missing = coverage(translator)
        report.append(f"{lang} ({hits} trechos, {missing} sem tradução)")
        source = add_alternates_to_portuguese(source, lang)
    home.write_text(source, encoding="utf-8")
    return ", ".join(report)


def link_international_directories(site: Path) -> int:
    """Add a visible international directory selector after generating the English home.

    The three directories are equivalent to one another, not to the full PT/EN
    home. Their reciprocal hreflang stays on the respective directory pages.
    Use project-absolute links so they work with the English home <base>.
    """
    destinations = (
        ("en/global/", "en", "English"),
        ("zh/", "zh-Hans", "简体中文"),
        ("ar/", "ar", "العربية"),
    )
    if not all((site / route / "index.html").is_file() for route, _, _ in destinations):
        return 0
    marker = '<!-- aldenirmed-international-directory:v1 -->'
    count = 0
    for relative, label in (("index.html", "Diretório internacional"), ("en/index.html", "International directory")):
        page = site / relative
        if not page.is_file():
            continue
        source = page.read_text(encoding="utf-8")
        if marker in source:
            continue
        main = re.search(r"<main\b[^>]*>", source, re.I)
        if main is None:
            raise ValueError(f"Main element not found in {relative}.")
        links = "".join(
            f'<a class="chip" href="{PUBLIC_PATH_PREFIX}{route}" lang="{lang}" hreflang="{lang}">{name}</a>'
            for route, lang, name in destinations
        )
        nav = (
            f'{marker}<nav class="shell" aria-label="{label}" '
            'style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;padding-block:14px;">'
            f'<strong>{label}:</strong>{links}</nav>'
        )
        source = source[:main.end()] + "\n" + nav + "\n" + source[main.end():]
        page.write_text(source, encoding="utf-8")
        count += 1
    return count


def write_search_discovery(root: Path, site: Path) -> tuple[int, int]:
    """Gera sitemap e robots a partir das rotas canônicas homologadas."""

    manifest = _load_json_object(root / "data/site_manifest.json", "Manifesto do site")
    routes = manifest.get("canonicalRoutes")
    if not isinstance(routes, dict):
        raise ValueError("Manifesto do site sem rotas canônicas.")
    html_paths = {"index.html"}
    for path in routes.values():
        if isinstance(path, str) and path.endswith(".html"):
            html_paths.add(path)
    urls = sorted(
        {
            canonical_url_for_html(PurePosixPath(path))
            for path in html_paths
            if (site / path).is_file()
        }
    )
    if PUBLIC_BASE_URL not in urls:
        raise ValueError("Homepage canônica ausente do artefato público.")
    # updatedAt descreve o inventário, não a revisão de cada página.
    # Omitir lastmod é preferível a anunciar uma data editorial sem evidência.
    urls = [url for url in urls if search_page_is_indexable(site, url)]

    entries = "\n".join(
        "  <url>\n"
        f"    <loc>{html_lib.escape(url)}</loc>\n"
        "  </url>"
        for url in urls
    )
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{entries}\n"
        "</urlset>\n"
    )
    (site / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    robots = (
        "User-agent: *\n"
        "Allow: /\n\n"
        f"Sitemap: {PUBLIC_BASE_URL}sitemap.xml\n"
    )
    (site / "robots.txt").write_text(robots, encoding="utf-8")
    # Em GitHub Pages de projeto este arquivo fica em /aldenirmed89/robots.txt.
    # Ele não controla o host; enviar sitemap.xml diretamente ao Search Console.
    write_html_search_index(site, urls, manifest)
    return len(urls), len(robots.splitlines())


def search_page_is_indexable(site: Path, url: str) -> bool:
    """Excluir redirects, noindex e canonicals de outra página do sitemap."""
    from urllib.parse import unquote, urljoin

    relative = unquote(url.removeprefix(PUBLIC_BASE_URL))
    path = site / (relative + "index.html" if not relative or relative.endswith("/") else relative)

    class Metadata(HTMLParser):
        def __init__(self):
            super().__init__()
            self.allowed = True

        def handle_starttag(self, tag, attrs):
            a = dict(attrs)
            if tag == "meta":
                if a.get("http-equiv", "").casefold() == "refresh":
                    self.allowed = False
                if a.get("name", "").casefold() in {"robots", "googlebot"}:
                    if set(re.split(r"[\s,]+", a.get("content", "").casefold())) & {"noindex", "none"}:
                        self.allowed = False
            if tag == "link" and "canonical" in a.get("rel", "").casefold().split():
                target = urljoin(url, a.get("href", ""))
                # /index.html e / são a mesma página preferencial.
                if target.endswith("/index.html"):
                    target = target[:-len("index.html")]
                if target != url:
                    self.allowed = False

    parser = Metadata()
    parser.feed(path.read_text(encoding="utf-8"))
    return parser.allowed


SITE_MAP_HUBS = (
    ("01_UpDown_Hub/index.html", "↕️ UpDown · revisões"),
    ("02_Biblioteca_IA_Engine/index.html", "📚 Biblioteca"),
    ("questoes/index.html", "🏆 Banco de questões TEMI"),
    ("blog-plantao/index.html", "🩺 Blog de Plantão UTI"),
    ("03_Calculadoras_E_Apps/index.html", "🧮 Calculadoras e apps"),
    ("04_Ebooks_Intensiva_Clinica/index.html", "📖 E-books"),
    ("07_Questoes_Comentadas/index.html", "✍️ Questões comentadas"),
    ("09_POCUS_Hub/index.html", "🔊 POCUS"),
    ("05_Midia_E_Feed/index.html", "🖼️ Card Feed"),
    ("desafios/index.html", "🎯 Desafios"),
    ("mnemonicos/index.html", "🧠 Mnemônicos"),
    ("15_Radar_Cientifico/index.html", "📡 Radar científico"),
    ("jornal-360/index.html", "📰 Jornal 360"),
    ("instalar/index.html", "📲 Instalar o app"),
)
SITE_MAP_ECOSYSTEM_PREFIXES = ("ecossistema/", "mensagens-que-importam/", "18_Centro_Tripulacao/", "19_Integridade_Editorial/", "20_Conheca_Aldenir/", "21_Central_Ativacao/", "creditos-autor/")


def _page_title(path: Path, fallback: str) -> str:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return fallback
    title = re.search(r"<title\b[^>]*>(.*?)</title\s*>", text, flags=re.I | re.S)
    if not title:
        return fallback
    label = html_lib.unescape(re.sub(r"<[^>]+>", "", title.group(1))).strip()
    return re.sub(r"\s+", " ", label) or fallback


def _site_map_sections(site: Path, manifest: dict | None = None) -> list[tuple[str, str, list[tuple[str, str]]]]:
    """Seções navegáveis do mapa (hubs, módulos, blog, calculadoras, ecossistema).

    Só entram arquivos presentes no artefato público, então o mapa nunca aponta para 404.
    """
    from urllib.parse import quote

    def url(relative: str) -> str:
        return PUBLIC_BASE_URL + quote(relative)

    def present(relative: str) -> bool:
        return (site / relative).is_file()

    manifest = manifest if isinstance(manifest, dict) else {}

    sections = []
    hubs = [(url(rel), label) for rel, label in SITE_MAP_HUBS if present(rel)]
    sections.append(("hubs", "🏠 Hubs principais", hubs))

    modules, seen = [], set()
    for item in manifest.get("modules", []) if isinstance(manifest.get("modules"), list) else []:
        rel = item.get("path") if isinstance(item, dict) else None
        if isinstance(rel, str) and rel.startswith(("01_Modulos_Clinicos/", "24_Semiologia/")) and present(rel) and rel not in seen:
            seen.add(rel)
            modules.append((url(rel), str(item.get("label") or rel)))
    sections.append(("modulos", "🩺 Módulos clínicos", sorted(modules, key=lambda x: x[1].casefold())))

    posts = []
    feed = site / "blog-plantao/data/posts.json"
    if feed.is_file():
        try:
            for post in json.loads(feed.read_text(encoding="utf-8")).get("posts", []):
                rel = post.get("url")
                if isinstance(rel, str) and present(rel):
                    posts.append((url(rel), str(post.get("title") or rel)))
        except (OSError, ValueError, AttributeError):
            posts = []
    sections.append(("blog", "📝 Blog de Plantão UTI", posts))

    tools = []
    for rel in sorted(p.relative_to(site).as_posix() for p in (site / "calculadoras").glob("*.html")) if (site / "calculadoras").is_dir() else []:
        tools.append((url(rel), _page_title(site / rel, rel)))
    for rel in ("13_RenalDose_Antimicrobianos/index.html", "14_SAPS3_Calculator/index.html"):
        if present(rel):
            tools.append((url(rel), _page_title(site / rel, rel)))
    if (site / "apps").is_dir():
        for page in sorted((site / "apps").glob("*/index.html")):
            rel = page.relative_to(site).as_posix()
            tools.append((url(rel), _page_title(page, rel)))
    sections.append(("calculadoras", "🧮 Calculadoras e apps", tools))

    eco, seen = [], set()
    routes = manifest.get("canonicalRoutes") if isinstance(manifest.get("canonicalRoutes"), dict) else {}
    for rel in routes.values():
        if isinstance(rel, str) and rel.endswith(".html") and rel.startswith(SITE_MAP_ECOSYSTEM_PREFIXES) and present(rel) and rel not in seen:
            seen.add(rel)
            eco.append((url(rel), _page_title(site / rel, rel)))
    sections.append(("ecossistema", "🌐 Ecossistema e projetos", sorted(eco, key=lambda x: x[1].casefold())))
    return [section for section in sections if section[2]]


def write_html_search_index(site: Path, urls: list[str], manifest: dict | None = None) -> None:
    """Mapa do site: seções navegáveis + índice estático das páginas do sitemap XML."""
    from urllib.parse import unquote

    def link(href: str, label: str) -> str:
        return f'<li><a href="{html_lib.escape(href, quote=True)}">{html_lib.escape(label)}</a></li>'

    entries = []
    for url in urls:
        relative = unquote(url.removeprefix(PUBLIC_BASE_URL))
        path = site / (relative + "index.html" if not relative or relative.endswith("/") else relative)
        entries.append(link(url, _page_title(path, relative)))

    sections = _site_map_sections(site, manifest)
    nav = "".join(f'<li><a href="#{sid}">{html_lib.escape(title)}</a></li>' for sid, title, _ in sections)
    blocks = "".join(
        f'<section id="{sid}" aria-labelledby="{sid}-t"><h2 id="{sid}-t">{html_lib.escape(title)} '
        f'<span class="n">{len(items)}</span></h2><ul class="grid">' + "".join(link(h, l) for h, l in items) + "</ul></section>"
        for sid, title, items in sections
    )
    html = '''<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Mapa do site | AldenirMed 360X</title>
<meta name="description" content="Mapa do site AldenirMed 360X: hubs, módulos clínicos de UTI, posts do Blog de Plantão, calculadoras e projetos públicos.">
<meta name="color-scheme" content="dark light">
<link rel="canonical" href="''' + PUBLIC_BASE_URL + '''mapa-do-site.html">
<style>
:root{--bg:#05070d;--panel:#0b1020;--line:#1d2742;--ink:#e8edf7;--mute:#9aa7c2;--acc:#5ad1ff;--acc2:#ffb347}
@media (prefers-color-scheme:light){:root{--bg:#f6f7fb;--panel:#fff;--line:#d9deea;--ink:#121826;--mute:#4f5b75;--acc:#0068a8;--acc2:#a85a00}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif}
a{color:var(--acc)}a:focus-visible{outline:3px solid var(--acc2);outline-offset:3px}
.skip{position:absolute;left:-999px}.skip:focus{left:12px;top:12px;background:var(--panel);padding:8px 12px}
.wrap{max-width:960px;margin:0 auto;padding:0 18px}
header.top{border-bottom:1px solid var(--line);padding:12px 0}header.top .wrap{display:flex;gap:14px;flex-wrap:wrap;align-items:center}
header.top strong{font-size:15px}header.top nav{margin-left:auto;display:flex;gap:12px;font-size:14px}
h1{font-size:clamp(26px,5vw,38px);line-height:1.15;margin:26px 0 8px}.lead{color:var(--mute);margin:0 0 14px}
.toc{display:flex;flex-wrap:wrap;gap:8px;list-style:none;padding:0;margin:14px 0 6px}
.toc a{display:inline-block;border:1px solid var(--line);border-radius:99px;padding:4px 12px;background:var(--panel);text-decoration:none;font-size:14px}
h2{font-size:21px;margin:30px 0 10px;padding-top:10px;border-top:1px solid var(--line)}.n{font:600 13px ui-monospace,monospace;color:var(--acc2)}
.grid{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:8px}
.grid li{background:var(--panel);border:1px solid var(--line);border-radius:10px}
.grid a{display:block;padding:10px 12px;text-decoration:none;min-height:44px}
details{margin:30px 0;background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:10px 16px}
summary{cursor:pointer;font-weight:600}details ul{columns:2 280px;padding-left:18px}details li{margin:.35rem 0;break-inside:avoid}
footer{border-top:1px solid var(--line);margin-top:30px;padding:18px 0 36px;color:var(--mute);font-size:14px}
</style>
</head><body><a class="skip" href="#conteudo">Pular para o conteúdo</a>
<header class="top"><div class="wrap"><strong>AldenirMed 360X</strong>
<nav aria-label="Atalhos"><a href="./">↩ Página inicial</a><a href="blog-plantao/index.html">🩺 Blog</a><a href="calculadoras/index.html">🧮 Calculadoras</a></nav></div></header>
<main id="conteudo" class="wrap"><h1>🗺️ Mapa do site</h1>
<p class="lead">Tudo o que está publicado, organizado por tipo. Abas, filtros e seções internas continuam dentro de cada módulo.</p>
<nav aria-label="Seções do mapa"><ul class="toc">''' + nav + '''<li><a href="#todas">📄 Todas as páginas</a></li></ul></nav>
''' + blocks + '''
<details id="todas"><summary>📄 Todas as páginas indexáveis (''' + str(len(entries)) + ''')</summary><ul>''' + "\n".join(entries) + '''</ul></details>
</main>
<footer><div class="wrap">Conteúdo educacional autoral. Não substitui julgamento clínico, diretrizes atualizadas nem o protocolo da sua instituição.</div></footer>
</body></html>
'''
    (site / "mapa-do-site.html").write_text(html, encoding="utf-8")


def build(root: Path, site: Path) -> int:
    root = root.resolve()
    site = site.resolve()
    if not root.is_dir() or root == Path(root.anchor):
        raise ValueError(f"Raiz insegura ou inexistente: {root}")
    if not is_within(site, root) or site == root:
        raise ValueError(f"Destino deve ser uma subpasta da raiz: {site}")

    missing = [relative for relative in REQUIRED if not (root / relative).exists()]
    if missing:
        print(f"❌ Entradas públicas obrigatórias ausentes: {len(missing)}")
        for relative in missing:
            print(f"   - {relative}")
        return 1

    library_manifest_allowlist = load_library_acervo_allowlist(root)
    validate_library_acervo(root, library_manifest_allowlist)
    library_plan = load_library_publication_plan(root, library_manifest_allowlist)
    library_allowlist = set(library_plan.public_acervo_allowlist)
    card_allowlist = load_card_public_allowlist(root)
    card_conflicts = validate_card_public_assets(root, card_allowlist)
    analytics_config = load_site_analytics_config(root)
    validate_clinical_publication(root)
    validate_public_downloads(root)

    if site.exists():
        shutil.rmtree(site)
    site.mkdir(parents=True)

    for relative in REQUIRED:
        copy_entry(
            root,
            site,
            relative,
            library_allowlist,
            card_allowlist,
            library_plan.excluded_repository_paths,
        )
    for relative in OPTIONAL:
        if (root / relative).exists():
            copy_entry(
                root,
                site,
                relative,
                library_allowlist,
                card_allowlist,
                library_plan.excluded_repository_paths,
            )
    for relative in PUBLIC_DOWNLOADS:
        copy_entry(
            root,
            site,
            relative,
            library_allowlist,
            card_allowlist,
            library_plan.excluded_repository_paths,
        )
    for logo in sorted(root.glob("logo_concept*.png")):
        copy_entry(
            root,
            site,
            logo.name,
            library_allowlist,
            card_allowlist,
            library_plan.excluded_repository_paths,
        )

    write_public_library_metadata(root, site, library_plan)
    if (site / "18_Centro_Tripulacao/index.html").is_file():
        try:
            from community_updates import build_updates
        except ModuleNotFoundError:
            from scripts_admin.community_updates import build_updates
        build_updates(root, site)
    (site / ".nojekyll").touch(exist_ok=True)
    rebranded = migrate_public_identity(site)
    attributed = inject_editorial_attribution(site)
    dated = inject_clinical_validity(root, site)
    enriched = inject_public_metadata(site, analytics_config)
    indexed_urls, _ = write_search_discovery(root, site)
    reading = inject_reading_modes(site)
    flow, trails = inject_site_flow(site)
    translated_homes = write_translated_homes(site)
    international_navigation = link_international_directories(site)
    github_downloads = point_large_downloads_to_github(site)
    normalize_permissions(site)
    total = sum(path.stat().st_size for path in site.rglob("*") if path.is_file())
    count = sum(1 for path in site.rglob("*") if path.is_file())
    print(f"✅ Artefato montado: {count} arquivo(s), {total / 1024 / 1024:.1f} MiB.")
    print(f"✨ Identidade AldenirMed89 aplicada a {rebranded} página(s) HTML.")
    print(f"🛡️ Atribuição editorial aplicada a {attributed} página(s) HTML.")
    print(f"⏳ Validade clínica mostrada em {dated} página(s) HTML.")
    print(f"🔎 Canonical e métricas preparados em {enriched} página(s) HTML.")
    print(f"📖 Modos de leitura (OpenDyslexic, Códice, Pergaminho) em {reading} página(s) HTML.")
    print(f"🧭 Continuidade entre páginas em {flow} página(s); barra de volta em {trails}.")
    print(f"🗺️ Sitemap público gerado com {indexed_urls} URL(s) canônicas.")
    print(f"🌐 Home bilíngue: versão(ões) traduzida(s) gerada(s) a partir da home PT: {translated_homes}.")
    print(f"🌐 Diretório internacional ligado em {international_navigation} home(s).")
    print(f"📦 Downloads grandes servidos pelo GitHub: {github_downloads} página(s) com link reescrito.")
    if analytics_config["enabled"]:
        print("📊 Métricas públicas habilitadas com contador de visitas registradas.")
    else:
        print("📊 Métricas públicas preparadas e desativadas até cadastro humano do provedor.")
    if card_conflicts:
        print(
            f"🛡️ Cópias de conflito preservadas localmente e excluídas do site: "
            f"{len(card_conflicts)}."
        )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Monta o site público por allowlist.")
    parser.add_argument("root", type=Path, nargs="?", default=Path.cwd())
    parser.add_argument("site", type=Path, nargs="?", default=Path("site"))
    args = parser.parse_args()

    root = args.root.resolve()
    site = args.site if args.site.is_absolute() else root / args.site
    try:
        return build(root, site)
    except (OSError, ValueError) as exc:
        print(f"❌ Falha segura ao montar artefato: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
