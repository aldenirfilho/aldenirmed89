#!/usr/bin/env python3
"""Gera as versões em inglês das imagens da home que têm texto em português.

Hoje: o cartão de lançamento 360X (1200×630), usado na abertura da home e como
cartão social (og:image). A arte original fica intacta; só a faixa de texto em
português é refeita em inglês com a mesma família tipográfica (Inter).

Uso: python3 scripts_admin/build_english_images.py [--check]
"""
from __future__ import annotations

import hashlib
import io
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets/brand-360x/aldenirmed-360x-launch-card.png"
TARGET = ROOT / "assets/i18n/en/aldenirmed-360x-launch-card-en.png"
FONT_DIR = Path("/usr/share/fonts/opentype/inter")
# Faixa ocupada pelas duas linhas em português no cartão original.
BOX = (505, 418, 1200, 515)
LINES = (
    ("Intensive Care, Internal Medicine, shifts and TEMI", "Inter-Regular.otf", 25, (163, 172, 186), 432),
    ("Project 360X · Sobral, Ceará, Brazil", "Inter-Regular.otf", 18, (122, 131, 145), 479),
)


def render() -> bytes:
    image = Image.open(SOURCE).convert("RGB")
    pixels = image.load()
    x0, y0, x1, y1 = BOX
    # Apaga o texto interpolando, coluna a coluna, o degradê de fundo acima e abaixo da faixa.
    for x in range(x0, x1):
        top = pixels[x, y0 - 2]
        bottom = pixels[x, y1 + 2]
        for y in range(y0, y1):
            t = (y - y0) / max(1, (y1 - y0))
            pixels[x, y] = tuple(round(a + (b - a) * t) for a, b in zip(top, bottom))
    draw = ImageDraw.Draw(image)
    for text, font_name, size, color, y in LINES:
        font = ImageFont.truetype(str(FONT_DIR / font_name), size)
        draw.text((522, y), text, font=font, fill=color)
    buffer = io.BytesIO()
    image.save(buffer, format="PNG", optimize=True)
    return buffer.getvalue()


def main() -> int:
    data = render()
    if "--check" in sys.argv:
        if not TARGET.exists():
            print(f"❌ ausente: {TARGET.relative_to(ROOT)}")
            return 1
        print("✅ imagem em inglês presente:", hashlib.sha256(TARGET.read_bytes()).hexdigest()[:12])
        return 0
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_bytes(data)
    print(f"🖼️ {TARGET.relative_to(ROOT)} ({len(data) // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
