#!/usr/bin/env python3
"""Gera o QR code estático que leva o celular à página de instalação do app.

O QR aponta para ``INSTALL_URL`` (página ``instalar/``), que mostra o botão
de instalar o AldenirMed 360X como aplicativo (PWA) no Android/Chrome/Edge
e o passo a passo do Safari no iPhone/iPad.

Saídas versionadas (sem serviço externo em tempo de execução):

* ``assets/install-qr/aldenirmed-360x-instalar-qr.svg``  vetor para impressão
* ``assets/install-qr/aldenirmed-360x-instalar-qr.png``  1024 px para divulgação
  (só quando o Pillow estiver instalado; o SVG não depende de nada)

Uso:
  python3 scripts_admin/build_install_qr.py          # gera os arquivos
  python3 scripts_admin/build_install_qr.py --check  # confere se o SVG está em dia

O codificador abaixo é uma implementação própria, só com a biblioteca padrão,
do QR Code modelo 2 (ISO/IEC 18004) em modo byte, e se autoverifica: depois de
montar a matriz ele relê os bits de formato, desfaz a máscara, confere o
Reed-Solomon e decodifica o texto antes de gravar qualquer arquivo.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTALL_URL = "https://aldenirfilho.github.io/aldenirmed89/instalar/?origem=qr"
OUT_DIR = ROOT / "assets/install-qr"
SVG_PATH = OUT_DIR / "aldenirmed-360x-instalar-qr.svg"
PNG_PATH = OUT_DIR / "aldenirmed-360x-instalar-qr.png"
ECL = "M"  # 15% de correção: bom equilíbrio entre densidade e robustez impressa
BORDER = 4  # zona de silêncio exigida pela norma (4 módulos)

# Tabelas da norma para as versões 1–10 (índice = versão).
ECC_PER_BLOCK = {
    "L": [-1, 7, 10, 15, 20, 26, 18, 20, 24, 30, 18],
    "M": [-1, 10, 16, 26, 18, 24, 16, 18, 22, 22, 26],
    "Q": [-1, 13, 22, 18, 26, 18, 24, 18, 22, 20, 24],
    "H": [-1, 17, 28, 22, 16, 22, 28, 26, 26, 24, 28],
}
NUM_BLOCKS = {
    "L": [-1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 4],
    "M": [-1, 1, 1, 1, 2, 2, 4, 4, 4, 5, 5],
    "Q": [-1, 1, 1, 2, 2, 4, 4, 6, 6, 8, 8],
    "H": [-1, 1, 1, 2, 4, 4, 4, 5, 6, 8, 8],
}
ECL_FORMAT_BITS = {"L": 1, "M": 0, "Q": 3, "H": 2}
MAX_VERSION = 10


# ── Reed-Solomon em GF(2^8), polinômio 0x11D ─────────────────────────────
def gf_mul(x: int, y: int) -> int:
    z = 0
    for i in reversed(range(8)):
        z = (z << 1) ^ ((z >> 7) * 0x11D)
        z ^= ((y >> i) & 1) * x
    return z


def rs_divisor(degree: int) -> list[int]:
    result = [0] * (degree - 1) + [1]
    root = 1
    for _ in range(degree):
        for j in range(degree):
            result[j] = gf_mul(result[j], root)
            if j + 1 < degree:
                result[j] ^= result[j + 1]
        root = gf_mul(root, 0x02)
    return result


def rs_remainder(data: list[int], divisor: list[int]) -> list[int]:
    result = [0] * len(divisor)
    for byte in data:
        factor = byte ^ result.pop(0)
        result.append(0)
        for i, coef in enumerate(divisor):
            result[i] ^= gf_mul(coef, factor)
    return result


# ── Geometria ─────────────────────────────────────────────────────────────
def raw_data_modules(ver: int) -> int:
    result = (16 * ver + 128) * ver + 64
    if ver >= 2:
        num_align = ver // 7 + 2
        result -= (25 * num_align - 10) * num_align - 55
        if ver >= 7:
            result -= 36
    return result


def data_codewords(ver: int, ecl: str) -> int:
    return raw_data_modules(ver) // 8 - ECC_PER_BLOCK[ecl][ver] * NUM_BLOCKS[ecl][ver]


def alignment_positions(ver: int) -> list[int]:
    if ver == 1:
        return []
    num_align = ver // 7 + 2
    step = (ver * 4 + num_align * 2 + 1) // (num_align * 2 - 2) * 2
    result = [ver * 4 + 10 - i * step for i in range(num_align - 1)] + [6]
    return list(reversed(result))


def format_bits(ecl: str, mask: int) -> int:
    data = ECL_FORMAT_BITS[ecl] << 3 | mask
    rem = data
    for _ in range(10):
        rem = (rem << 1) ^ ((rem >> 9) * 0x537)
    return (data << 10 | rem) ^ 0x5412


def format_coordinates(size: int) -> tuple[list[tuple[int, int]], list[tuple[int, int]]]:
    """Posições (x, y) dos 15 bits de formato, cópia 1 e cópia 2 (bit 0 primeiro)."""
    first = [(8, i) for i in range(6)] + [(8, 7), (8, 8), (7, 8)]
    first += [(14 - i, 8) for i in range(9, 15)]
    second = [(size - 1 - i, 8) for i in range(8)]
    second += [(8, size - 15 + i) for i in range(8, 15)]
    return first, second


MASKS = [
    lambda x, y: (x + y) % 2 == 0,
    lambda x, y: y % 2 == 0,
    lambda x, y: x % 3 == 0,
    lambda x, y: (x + y) % 3 == 0,
    lambda x, y: (x // 3 + y // 2) % 2 == 0,
    lambda x, y: x * y % 2 + x * y % 3 == 0,
    lambda x, y: (x * y % 2 + x * y % 3) % 2 == 0,
    lambda x, y: ((x + y) % 2 + x * y % 3) % 2 == 0,
]


class QrMatrix:
    def __init__(self, ver: int):
        self.ver = ver
        self.size = ver * 4 + 17
        self.modules = [[False] * self.size for _ in range(self.size)]
        self.function = [[False] * self.size for _ in range(self.size)]

    def set_function(self, x: int, y: int, dark: bool) -> None:
        self.modules[y][x] = dark
        self.function[y][x] = True

    def draw_function_patterns(self) -> None:
        size = self.size
        for i in range(size):
            self.set_function(6, i, i % 2 == 0)
            self.set_function(i, 6, i % 2 == 0)
        for cx, cy in ((3, 3), (size - 4, 3), (3, size - 4)):
            for dy in range(-4, 5):
                for dx in range(-4, 5):
                    x, y = cx + dx, cy + dy
                    if 0 <= x < size and 0 <= y < size:
                        self.set_function(x, y, max(abs(dx), abs(dy)) not in (2, 4))
        positions = alignment_positions(self.ver)
        last = len(positions) - 1
        for i, ax in enumerate(positions):
            for j, ay in enumerate(positions):
                if (i, j) in ((0, 0), (0, last), (last, 0)):
                    continue
                for dy in range(-2, 3):
                    for dx in range(-2, 3):
                        self.set_function(ax + dx, ay + dy, max(abs(dx), abs(dy)) != 1)
        self.draw_format(0)  # reserva as posições; o valor real vem depois da máscara
        if self.ver >= 7:
            rem = self.ver
            for _ in range(12):
                rem = (rem << 1) ^ ((rem >> 11) * 0x1F25)
            bits = self.ver << 12 | rem
            for i in range(18):
                bit = (bits >> i) & 1 == 1
                a, b = size - 11 + i % 3, i // 3
                self.set_function(a, b, bit)
                self.set_function(b, a, bit)

    def draw_format(self, mask: int) -> None:
        bits = format_bits(ECL, mask)
        first, second = format_coordinates(self.size)
        for i, (x, y) in enumerate(first):
            self.set_function(x, y, (bits >> i) & 1 == 1)
        for i, (x, y) in enumerate(second):
            self.set_function(x, y, (bits >> i) & 1 == 1)
        self.set_function(8, self.size - 8, True)  # módulo escuro fixo

    def codeword_path(self):
        size = self.size
        right = size - 1
        while right >= 1:
            if right == 6:
                right = 5
            for vert in range(size):
                for j in range(2):
                    x = right - j
                    upward = ((right + 1) & 2) == 0
                    y = size - 1 - vert if upward else vert
                    if not self.function[y][x]:
                        yield x, y
            right -= 2

    def draw_codewords(self, data: list[int]) -> None:
        total = len(data) * 8
        for i, (x, y) in enumerate(self.codeword_path()):
            if i < total:
                self.modules[y][x] = (data[i >> 3] >> (7 - (i & 7))) & 1 == 1

    def apply_mask(self, mask: int) -> None:
        test = MASKS[mask]
        for y in range(self.size):
            for x in range(self.size):
                if not self.function[y][x] and test(x, y):
                    self.modules[y][x] = not self.modules[y][x]

    def penalty(self) -> int:
        size, m = self.size, self.modules
        score = 0
        lines = [m[y] for y in range(size)] + [[m[y][x] for y in range(size)] for x in range(size)]
        finder_a = [True, False, True, True, True, False, True, False, False, False, False]
        finder_b = list(reversed(finder_a))
        for line in lines:
            run, color = 0, None
            for cell in line:
                if cell == color:
                    run += 1
                else:
                    if run >= 5:
                        score += run - 2
                    color, run = cell, 1
            if run >= 5:
                score += run - 2
            padded = [False] * 4 + list(line) + [False] * 4
            for i in range(len(padded) - 10):
                window = padded[i : i + 11]
                if window == finder_a or window == finder_b:
                    score += 40
        for y in range(size - 1):
            for x in range(size - 1):
                c = m[y][x]
                if c == m[y][x + 1] == m[y + 1][x] == m[y + 1][x + 1]:
                    score += 3
        dark = sum(sum(row) for row in m)
        total = size * size
        k = (abs(dark * 20 - total * 10) + total - 1) // total - 1
        score += max(k, 0) * 10
        return score


def encode_codewords(text: str, ecl: str) -> tuple[int, list[int]]:
    payload = text.encode("utf-8")
    for ver in range(1, MAX_VERSION + 1):
        count_bits = 8 if ver <= 9 else 16
        capacity_bits = data_codewords(ver, ecl) * 8
        needed = 4 + count_bits + len(payload) * 8
        if needed <= capacity_bits:
            break
    else:
        raise ValueError("Texto longo demais para as versões suportadas")
    bits: list[int] = []

    def append(value: int, length: int) -> None:
        bits.extend((value >> i) & 1 for i in reversed(range(length)))

    append(0b0100, 4)
    append(len(payload), count_bits)
    for byte in payload:
        append(byte, 8)
    append(0, min(4, capacity_bits - len(bits)))
    append(0, (-len(bits)) % 8)
    pad = 0xEC
    while len(bits) < capacity_bits:
        append(pad, 8)
        pad ^= 0xEC ^ 0x11
    data = [int("".join(map(str, bits[i : i + 8])), 2) for i in range(0, len(bits), 8)]
    return ver, data


def add_ecc_and_interleave(ver: int, ecl: str, data: list[int]) -> list[int]:
    num_blocks = NUM_BLOCKS[ecl][ver]
    ecc_len = ECC_PER_BLOCK[ecl][ver]
    raw_codewords = raw_data_modules(ver) // 8
    num_short = num_blocks - raw_codewords % num_blocks
    short_len = raw_codewords // num_blocks
    divisor = rs_divisor(ecc_len)
    blocks, k = [], 0
    for i in range(num_blocks):
        size = short_len - ecc_len + (0 if i < num_short else 1)
        dat = data[k : k + size]
        k += size
        ecc = rs_remainder(dat, divisor)
        if i < num_short:
            dat = dat + [0]
        blocks.append(dat + ecc)
    result = []
    for i in range(len(blocks[0])):
        for j, block in enumerate(blocks):
            if i != short_len - ecc_len or j >= num_short:
                result.append(block[i])
    return result


def build_matrix(text: str) -> QrMatrix:
    ver, data = encode_codewords(text, ECL)
    codewords = add_ecc_and_interleave(ver, ECL, data)
    best, best_score = None, None
    for mask in range(8):
        qr = QrMatrix(ver)
        qr.draw_function_patterns()
        qr.draw_codewords(codewords)
        qr.apply_mask(mask)
        qr.draw_format(mask)
        score = qr.penalty()
        if best_score is None or score < best_score:
            best, best_score = qr, score
    assert best is not None
    return best


# ── Autoverificação: relê a matriz como um leitor faria ───────────────────
def verify_matrix(qr: QrMatrix, expected: str) -> None:
    size = qr.size
    first, second = format_coordinates(size)
    read_1 = sum(int(qr.modules[y][x]) << i for i, (x, y) in enumerate(first))
    read_2 = sum(int(qr.modules[y][x]) << i for i, (x, y) in enumerate(second))
    if read_1 != read_2:
        raise AssertionError("As duas cópias do formato divergem")
    matches = [(e, m) for e in "LMQH" for m in range(8) if format_bits(e, m) == read_1]
    if matches != [(ECL, matches[0][1])]:
        raise AssertionError(f"Formato ilegível: {matches}")
    mask = matches[0][1]
    if not qr.modules[size - 8][8]:
        raise AssertionError("Módulo escuro ausente")
    bits = []
    for x, y in qr.codeword_path():
        bit = qr.modules[y][x] ^ MASKS[mask](x, y)
        bits.append(int(bit))
    raw = raw_data_modules(qr.ver) // 8
    codewords = [int("".join(map(str, bits[i * 8 : i * 8 + 8])), 2) for i in range(raw)]
    num_blocks = NUM_BLOCKS[ECL][qr.ver]
    ecc_len = ECC_PER_BLOCK[ECL][qr.ver]
    num_short = num_blocks - raw % num_blocks
    short_len = raw // num_blocks
    blocks = [[] for _ in range(num_blocks)]
    it = iter(codewords)
    for i in range(short_len + 1):
        for j in range(num_blocks):
            if i == short_len - ecc_len and j < num_short:
                continue
            blocks[j].append(next(it))
    divisor = rs_divisor(ecc_len)
    data: list[int] = []
    for block in blocks:
        dat, ecc = block[:-ecc_len], block[-ecc_len:]
        if rs_remainder(dat, divisor) != ecc:
            raise AssertionError("Reed-Solomon não confere")
        data.extend(dat)
    stream = "".join(f"{b:08b}" for b in data)
    if stream[:4] != "0100":
        raise AssertionError("Modo diferente de byte")
    count_bits = 8 if qr.ver <= 9 else 16
    length = int(stream[4 : 4 + count_bits], 2)
    start = 4 + count_bits
    payload = bytes(int(stream[start + i * 8 : start + i * 8 + 8], 2) for i in range(length))
    if payload.decode("utf-8") != expected:
        raise AssertionError("Texto decodificado diferente do esperado")


def self_test() -> None:
    # Vetor conhecido (HELLO WORLD, 1-M): bloco de dados → 10 códigos de correção.
    data = [32, 91, 11, 120, 209, 114, 220, 77, 67, 64, 236, 17, 236, 17, 236, 17]
    expected = [196, 35, 39, 119, 235, 215, 231, 226, 93, 23]
    if rs_remainder(data, rs_divisor(10)) != expected:
        raise AssertionError("Reed-Solomon falhou no vetor de referência")
    # Formato conhecido: nível M, máscara 0 → 101010000010010.
    if format_bits("M", 0) != 0b101010000010010:
        raise AssertionError("Bits de formato fora da norma")
    if alignment_positions(4) != [6, 26] or alignment_positions(7) != [6, 22, 38]:
        raise AssertionError("Posições de alinhamento fora da norma")


# ── Saídas ────────────────────────────────────────────────────────────────
def render_svg(qr: QrMatrix) -> str:
    dim = qr.size + BORDER * 2
    path = []
    for y in range(qr.size):
        x = 0
        while x < qr.size:
            if qr.modules[y][x]:
                start = x
                while x < qr.size and qr.modules[y][x]:
                    x += 1
                path.append(f"M{start + BORDER},{y + BORDER}h{x - start}v1h-{x - start}z")
            else:
                x += 1
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {dim} {dim}" '
        f'width="{dim * 10}" height="{dim * 10}" shape-rendering="crispEdges" '
        'role="img" aria-labelledby="qrTitle">\n'
        '<title id="qrTitle">QR code: instalar o app AldenirMed 360X '
        f"({INSTALL_URL})</title>\n"
        f'<rect width="{dim}" height="{dim}" fill="#ffffff"/>\n'
        f'<path fill="#071422" d="{"".join(path)}"/>\n'
        "</svg>\n"
    )


def render_png(qr: QrMatrix, path: Path) -> bool:
    try:
        from PIL import Image
    except ImportError:
        return False
    dim = qr.size + BORDER * 2
    scale = max(1, 1024 // dim)
    image = Image.new("1", (dim, dim), 1)
    for y in range(qr.size):
        for x in range(qr.size):
            if qr.modules[y][x]:
                image.putpixel((x + BORDER, y + BORDER), 0)
    image = image.resize((dim * scale, dim * scale), Image.NEAREST)
    image.save(path, optimize=True)
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="só confere o SVG versionado")
    args = parser.parse_args()
    self_test()
    qr = build_matrix(INSTALL_URL)
    verify_matrix(qr, INSTALL_URL)
    svg = render_svg(qr)
    if args.check:
        current = SVG_PATH.read_text(encoding="utf-8") if SVG_PATH.exists() else ""
        if current != svg:
            print(f"❌ {SVG_PATH.relative_to(ROOT)} desatualizado: rode o script sem --check")
            return 1
        print(f"✅ QR de instalação em dia (versão {qr.ver}-{ECL}, {INSTALL_URL})")
        return 0
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    SVG_PATH.write_text(svg, encoding="utf-8")
    print(f"✅ {SVG_PATH.relative_to(ROOT)} (versão {qr.ver}-{ECL}, {qr.size}×{qr.size} módulos)")
    if render_png(qr, PNG_PATH):
        print(f"✅ {PNG_PATH.relative_to(ROOT)}")
    else:
        print("ℹ️ Pillow ausente: PNG não regenerado (o SVG basta para impressão)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
