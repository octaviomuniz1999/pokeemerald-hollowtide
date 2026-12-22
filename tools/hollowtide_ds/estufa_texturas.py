#!/usr/bin/env python3
"""Texturas desenhadas para a estufa do Nevard (T07GYM0101), gravadas no lugar de texturas do conjunto 52 que o novo
interior nao usa (mesmo tamanho; acrescentar textura travava o jogo, trocar no lugar nao):
  t_j_slope (32x32)  -> tijolo claro (paredes, bordas de canal)     paleta ht_tijolo
  t_j_karten (32x32) -> vidraca azul-clara com moldura               paleta ht_vidro
  t_j_kadan1 (16x16) -> tabuas de madeira (nave, passarela, canteiros) paleta ht_madeira
Paletas extras (sem textura nova): ht_moldura e ht_tapete (entrada, sobre o piso t_j_yuka1).
Formato 3 do DS: 16 cores, 4 bits por ponto (o primeiro ponto no nibble baixo)."""
import struct

TEXTURAS = {}      # nome do conjunto -> (largura, altura, funcao(x, y) -> indice, paleta [(r, g, b)] de 16, nome da paleta)


def _h(a, b, c=0): return ((a * 73856093) ^ (b * 19349663) ^ (c * 83492791)) & 0xFFFF


def tijolo(x, y):
    r = y // 8; bx = (x + (8 if r % 2 else 0)) % 16
    if y % 8 == 7 or bx == 15: return 1
    if y % 8 == 0: return 3
    if bx == 14: return 4
    return 5 if _h(r, (x + (8 if r % 2 else 0)) // 16) % 3 == 0 else 2


def vidro(x, y):
    if x < 2 or y < 2 or x > 29 or y > 29: return 1
    if x == 2 or y == 2 or x == 29 or y == 29: return 2
    d = (x + y) % 16
    if d in (5, 6) and 5 < x < 27: return 6
    return 3 + min(2, (y - 3) // 9)


def madeira(x, y):
    r = y // 4
    if y % 4 == 3: return 1
    if y % 4 == 0: return 4
    if y % 4 == 1 and x in (1, 14): return 1
    if _h(x // 3, r, 7) % 11 == 0 and x % 3 == 1: return 5
    return 2 if r % 2 == 0 else 3


TEXTURAS["t_j_slope"] = (32, 32, tijolo, "ht_tijolo", [(255, 0, 255), (152, 126, 82), (236, 218, 168), (250, 241, 207),
                                                       (212, 190, 136), (228, 207, 152)] + [(0, 0, 0)] * 10)
TEXTURAS["t_j_karten"] = (32, 32, vidro, "ht_vidro", [(255, 0, 255), (247, 245, 232), (196, 200, 188), (168, 222, 247),
                                                     (190, 233, 251), (208, 241, 253), (244, 253, 255)] + [(0, 0, 0)] * 9)
TEXTURAS["t_j_kadan1"] = (16, 16, madeira, "ht_madeira", [(255, 0, 255), (84, 52, 26), (178, 120, 64), (162, 106, 54),
                                                         (206, 146, 86), (150, 96, 48)] + [(0, 0, 0)] * 10)


# paleta do tapete da entrada (sobre o piso t_j_yuka1): vermelho vivo, tons proximos, para o desenho nao ficar liso demais
EXTRA_PAL = {"ht_moldura": ("t_j_yuka1", [(146, 78, 74), (152, 82, 78), (140, 72, 70), (156, 86, 80), (146, 78, 74), (138, 70, 68), (152, 82, 78),
                                          (144, 76, 72), (146, 78, 74), (152, 82, 78), (140, 72, 70), (156, 86, 80), (146, 78, 74),
                                          (138, 70, 68), (152, 82, 78), (144, 76, 72)]),
             "ht_tapete": ("t_j_yuka1", [(226, 40, 44), (236, 52, 52), (216, 34, 40), (240, 64, 60), (226, 40, 44), (206, 30, 36),
                                         (236, 52, 52), (222, 38, 42), (226, 40, 44), (236, 52, 52), (216, 34, 40), (240, 64, 60),
                                         (226, 40, 44), (206, 30, 36), (236, 52, 52), (222, 38, 42)])}
TRANSPARENTE = set()


def pixels(nome):
    w, h, f, _, _ = TEXTURAS[nome]
    idx = [f(x, y) for y in range(h) for x in range(w)]
    return bytes(idx[i] | (idx[i + 1] << 4) for i in range(0, len(idx), 2))


def paleta(nome):
    cs = EXTRA_PAL[nome][1] if nome in EXTRA_PAL else TEXTURAS[nome][4]
    return struct.pack("<16H", *[(r * 31 // 255) | ((g * 31 // 255) << 5) | ((b * 31 // 255) << 10) for r, g, b in cs])


def png(nome, path, escala=8, pal=None):
    from PIL import Image
    w, h, f, _, cs = TEXTURAS[nome]
    if pal: cs = EXTRA_PAL[pal][1]
    im = Image.new("RGB", (w, h)); im.putdata([cs[f(x, y)] for y in range(h) for x in range(w)])
    im.resize((w * escala, h * escala), Image.NEAREST).save(path)
