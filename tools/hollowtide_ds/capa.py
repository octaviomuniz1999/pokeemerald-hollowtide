#!/usr/bin/env python3
"""Titulo da capa da Pokedex: "JOHTO POKeDEX" vira "LUNIA POKeDEX" (so pecas oficiais, montadas da ROM no build).

NARC a/0/6/8: tela 7 ("JOHTO POKeDEX"), tela 8 ("NATIONAL POKeDEX", nao muda), pecas 4bpp no membro 1 (paleta 9).
Origem de cada letra, recortada das imagens das duas telas (colunas em pixels):
  L 78-87, N 10-20, I 41-44, A 67-77     do "NATIONAL"
  U                                      hastes do H do "JOHTO" (44-54, linhas retas do alto) + curva de baixo do O do
                                         "NATIONAL" (45-55): o HeartGold nao tem U nessa fonte
  "POKeDEX" 80-154                       do "JOHTO POKeDEX", como esta
O sublinhado usa as pontas e o meio do original; o contorno de 1 px segue o do original. Nenhum grafico no repositorio.
A tela 7 so e carregada pela capa da Pokedex (overlay 18); pecas novas entram no fim do membro 1.

Uso: capa.py apply ROM.nds
"""
import struct
import sys

import ndspy.lz10
import ndspy.narc
import ndspy.rom
import numpy as np

NARC, PECAS, TELA, TELA_NACIONAL, PALETA = "a/0/6/8", 1, 7, 8, 9
OURO = (3, 4, 5, 11)                       # indices das letras (ouro, degrade e suavizacao)
CONTORNO, FUNDO_FORA, BORDA_FORA = 1, 7, 8  # contorno escuro (e o aparelho), vermelho, borda do aparelho


def _abre(b):
    return (bytearray(ndspy.lz10.decompress(b)), True) if b[:1] == b"\x10" else (bytearray(b), False)


def _fecha(d, comp):
    return bytes(ndspy.lz10.compress(bytes(d))) if comp else bytes(d)


def pecas4(d):
    n = struct.unpack_from("<I", d, 0x28)[0]
    r = np.frombuffer(bytes(d), np.uint8, n, 0x30)
    a = np.empty(n * 2, np.uint8)
    a[0::2], a[1::2] = r & 15, r >> 4
    return a.reshape(-1, 8, 8)


def imagem(tela, pecas):
    """Indices de cor (32x176) de uma tela de titulo."""
    w, h = struct.unpack_from("<HH", tela, 0x18)
    m = struct.unpack_from("<%dH" % (w * h // 64), tela, 0x24)
    img = np.zeros((h, w), np.uint8)
    for k, e in enumerate(m):
        t = pecas[e & 0x3FF]
        t = t[:, ::-1] if e & 0x400 else t
        t = t[::-1] if e & 0x800 else t
        y, x = divmod(k, w // 8)
        img[y * 8:y * 8 + 8, x * 8:x * 8 + 8] = t
    return img


def _letra(img, x0, x1):
    s = img[4:23, x0:x1]
    return np.where(np.isin(s, OURO), s, 0)


def _dilata(m, diagonais):
    r = m.copy()
    passos = [(1, 0), (-1, 0), (0, 1), (0, -1)] + ([(1, 1), (1, -1), (-1, 1), (-1, -1)] if diagonais else [])
    for d in passos:
        r |= np.roll(m, d, (0, 1))
    return r


def letras(johto, national):
    """[(letra, colunas vazias depois)] de "LUNIA POKeDEX"."""
    h, o = _letra(johto, 44, 54), _letra(national, 45, 55)
    u = o.copy()
    u[:10] = h[0]                              # linhas 4..13: hastes retas; 14..22: a curva do O
    return [(_letra(national, 78, 87), 1), (u, 1), (_letra(national, 10, 20), 1), (_letra(national, 41, 44), 1),
            (_letra(national, 67, 77), 5), (_letra(johto, 80, 154), 0)]


def titulo(johto, national):
    """A imagem 32x176 da capa nova, com o fundo, o sublinhado e o contorno do original."""
    pecas = letras(johto, national)
    c = np.tile(johto[0], (32, 1))             # o aparelho e reto nessa faixa: a linha 0 e o fundo sem titulo
    largura = sum(g.shape[1] + e for g, e in pecas)
    x0 = x = 88 - largura // 2                 # 88: centro do titulo original (colunas 22..154)
    for g, e in pecas:
        d = c[4:23, x:x + g.shape[1]]
        d[g > 0] = g[g > 0]
        x += g.shape[1] + e
    fim = x - pecas[-1][1]
    for r in (24, 25):                         # sublinhado
        o = johto[r, 22:154]
        c[r, x0:fim] = np.concatenate([o[:2], np.full(fim - x0 - 4, o[60]), o[-2:]])
    texto = np.isin(c, OURO)
    contorno = _dilata(texto, True) & ~texto
    c[contorno] = CONTORNO
    c[_dilata(contorno | texto, False) & (c == FUNDO_FORA)] = BORDA_FORA
    return c


def monta(img, pecas):
    """(entradas da tela, pecas novas): reaproveita as pecas que ja existem (tambem espelhadas)."""
    todas = [p.tobytes() for p in pecas]
    achadas = {}
    for i, p in enumerate(pecas):
        for flip, q in ((0, p), (0x400, p[:, ::-1]), (0x800, p[::-1]), (0xC00, p[::-1, ::-1])):
            achadas.setdefault(q.tobytes(), i | flip)
    entradas, novas = [], []
    for y in range(img.shape[0] // 8):
        for x in range(img.shape[1] // 8):
            p = img[y * 8:y * 8 + 8, x * 8:x * 8 + 8]
            k = p.tobytes()
            if k not in achadas:
                achadas[k] = len(todas) + len(novas)
                novas.append(p.copy())
            entradas.append(achadas[k] | PALETA << 12)
    return entradas, novas


def apply(rom_path):
    rom = ndspy.rom.NintendoDSRom.fromFile(rom_path)
    narc = ndspy.narc.NARC(rom.getFileByName(NARC))
    (dp, cp), (t7, c7), (t8, _) = (_abre(bytes(narc.files[i])) for i in (PECAS, TELA, TELA_NACIONAL))
    pecas = pecas4(dp)
    assert dp[:4] == b"RGCN" and len(pecas) == 280 and struct.unpack_from("<HH", t7, 0x18) == (176, 32), \
        "capa: imagens da Pokedex inesperadas (ja aplicado?)"
    entradas, novas = monta(titulo(imagem(t7, pecas), imagem(t8, pecas)), pecas)
    struct.pack_into("<%dH" % len(entradas), t7, 0x24, *entradas)
    extra = b"".join(bytes((p.ravel()[0::2] | p.ravel()[1::2] << 4).tolist()) for p in novas)
    # RGCN: cabecalho, bloco RAHC (pecas) e, depois dele, o SOPC, que fica no fim
    fim = 0x10 + struct.unpack_from("<I", dp, 0x14)[0]
    assert fim == 0x30 + 280 * 32, "capa: pecas com bloco extra"
    dp[fim:fim] = extra
    struct.pack_into("<I", dp, 8, len(dp))                          # tamanho do arquivo
    struct.pack_into("<I", dp, 0x14, fim - 0x10 + len(extra))       # tamanho do bloco RAHC
    struct.pack_into("<HH", dp, 0x18, 0xFFFF, 0xFFFF)               # sem leiaute em linhas e colunas
    struct.pack_into("<I", dp, 0x28, fim - 0x30 + len(extra))       # tamanho das pecas
    narc.files[PECAS], narc.files[TELA] = _fecha(dp, cp), _fecha(t7, c7)
    rom.setFileByName(NARC, narc.save())
    rom.saveToFile(rom_path)
    print(f"capa: LUNIA POKeDEX na tela {TELA} de {NARC} ({len(novas)} pecas novas)")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "apply":
        apply(sys.argv[2])
    else:
        sys.exit(__doc__)
