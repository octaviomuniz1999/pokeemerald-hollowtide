#!/usr/bin/env python3
"""Capa da Pokedex ("LUNIA POKeDEX", capa.py) e rostos do Trainer Card (cartao.py), na ROM de conteudo + provas/visual.

1. Na ROM pronta: a tela 7 de a/0/6/8 e a montagem da capa (a NATIONAL nao muda); as telas 51 e 52 de a/0/4/9 mostram nas
   oito casas os rostos de cartao.json (os do HeartGold identicos aos originais; Fantina e Byron do Platinum, ou a
   reserva sem a ROM dele), a parte de Kanto e os bancos de paleta originais nao mudam.
2. No jogo: a capa nos dois modos (regional e nacional); o cartao com 0, 1, 4 e 8 insignias (os rostos na tela, a
   insignia por cima da casa ganha e so nela), virar o cartao, voltar e fechar para o campo.
Precisa de ROM_BASE (a HeartGold original; o regressao.sh exporta). Uso: qa_capa_cartao.py ROM ESTADO_DO_QUARTO PASTA
"""
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(__file__))
import ndspy.narc
import ndspy.rom
import numpy as np
from PIL import Image

import capa as C
import cartao as K
import lunia_mundo as L
from qa_mapa_voo import Teste
from sdat_musica import achar_platinum

CARTAO = json.load(open(os.path.join(L.REPO, "hollowtide_ds/patches/content/cartao.json"), encoding="utf-8"))
TITULO = (40, 216)                                   # canto do titulo na captura (tela de baixo)
CARTAO_DE_BAIXO = (slice(208, 320), slice(6, 250))    # o cartao (sem o fundo que anda e sem o relogio que pisca)
OUROS = ((240, 184, 40), (224, 168, 56), (200, 144, 72))


def _narc(rom, nome):
    return ndspy.narc.NARC(rom.getFileByName(nome)).files


def _rgb(cores):
    c = np.array(cores, int)
    return np.stack([(c & 31) * 8, (c >> 5 & 31) * 8, (c >> 10 & 31) * 8], -1).astype(np.uint8)


def titulos(rom):
    f = _narc(rom, C.NARC)
    pecas = C.pecas4(C._abre(bytes(f[C.PECAS]))[0])
    return [C.imagem(C._abre(bytes(f[t]))[0], pecas) for t in (C.TELA, C.TELA_NACIONAL)]


class Cartao:
    def __init__(self, rom):
        f = _narc(rom, K.NARC)
        self.pecas = K.pecas4(K._abre(bytes(f[K.PECAS]))[0])
        self.pal = np.frombuffer(bytes(K._abre(bytes(f[K.PALETA]))[0]), "<u2", 256, 0x28)
        self.telas = {t: K._abre(bytes(f[t]))[0] for t in (K.TELA_JOHTO, K.TELA_DUAS)}

    def cor(self, ent):
        return _rgb(self.pal[(ent[0] >> 12) * 16 + K.rosto(self.pecas, ent).astype(int)])


def na_rom(rom, base, pl):
    """Confere os dados e devolve (ok, titulos esperados, rostos esperados das oito casas)."""
    ok = True
    (t7, t8), (b7, b8) = titulos(rom), titulos(base)
    capa = C.titulo(b7, b8)
    ok &= _diz("capa: tela 7 e a montagem LUNIA", (t7 == capa).all() and not (t7 == b7).all())
    ok &= _diz("capa: tela NATIONAL igual a original", (t8 == b8).all())

    novo, velho = Cartao(rom), Cartao(base)
    orig = K.originais(velho.telas[K.TELA_DUAS])
    fundo = K.molde(velho.pecas, orig)
    comuns = [int(v) for v in velho.pal[48:64]]
    esperados = []
    for e in CARTAO["casas"]:
        if "platinum" in e and pl:
            img, banco = K.rosto_platinum(pl, e["platinum"], fundo, comuns)
            esperados.append(_rgb(np.array(banco)[img]))
        else:
            esperados.append(velho.cor(orig[e.get("reserva", e["rosto"])]))
    for tela, linhas in ((K.TELA_JOHTO, K.LINHAS_JOHTO), (K.TELA_DUAS, K.LINHAS_DUAS[:2])):
        ruins = [e["lider"] for i, e in enumerate(CARTAO["casas"]) if not np.array_equal(
            novo.cor(K.entradas(novo.telas[tela], K.COLUNAS[i % 4], linhas[i // 4])), esperados[i])]
        ok &= _diz(f"cartao: tela {tela} com os rostos de Lunia {ruins or ''}", not ruins)
    kanto = all(K.entradas(novo.telas[52], K.COLUNAS[i % 4], K.LINHAS_DUAS[2 + i // 4]) == orig[n] and
                np.array_equal(novo.cor(orig[n]), velho.cor(orig[n])) for i, n in enumerate(K.ROSTOS[8:]))
    ok &= _diz("cartao: rostos de Kanto (segunda pagina) como no original", kanto)
    ok &= _diz("cartao: bancos de paleta originais iguais", np.array_equal(novo.pal[:192], velho.pal[:192]))
    return ok, (capa, b8), esperados


def _diz(texto, ok):
    print(f"{texto}: {'ok' if ok else 'FALHOU'}")
    return bool(ok)


def foto(t, nome):
    return np.array(Image.open(t.foto(nome)).convert("RGB"))


def confere_capa(t, nome, esperado):
    x, y = TITULO
    r = foto(t, nome)[y:y + 32, x:x + 176]
    ouro = np.zeros(r.shape[:2], bool)
    for c in OUROS:
        ouro |= (r == c).all(2)
    dif = int((ouro != np.isin(esperado, (3, 4, 5))).sum())
    return _diz(f"jogo: {nome} ({dif} pontos diferentes)", dif == 0)


def main(rom_path, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    base_path = os.environ["ROM_BASE"]
    base = ndspy.rom.NintendoDSRom.fromFile(base_path)
    pl_path = achar_platinum(None, base_path)
    if not pl_path:
        print("aviso: sem a ROM do Platinum; Jay e Vessel conferidos com o rosto reserva do HeartGold")
    pl = ndspy.rom.NintendoDSRom.fromFile(pl_path) if pl_path else None
    ok, (capa, nacional), rostos = na_rom(ndspy.rom.NintendoDSRom.fromFile(rom_path), base, pl)
    t = Teste(rom_path, estado, pasta)
    d = t.d

    bichos = [291]
    for sp in (246, 373, 131, 349, 163):
        bichos += [137, sp, 30, 0, 0, 0, 0x800C]
    for modo, esperado, antes in (("capa_regional", capa, b""),
                                  ("capa_nacional", nacional, struct.pack("<HBH", 477, 1, 0x800C))):
        t.ir(*L.D(25, 18), extra=(107,), bruto=antes + struct.pack("<%dH" % len(bichos), *bichos))
        for _ in range(8):
            d.press("B", 4, 30)
        d.touch(43, 36, 8, 300)                              # menu: POKEDEX
        ok &= confere_capa(t, modo, esperado)

    for n in (0, 1, 4, 8):
        ops = [v for b in range(n) for v in (295, b)]
        w = t.ir(*L.D(25, 18), extra=(284,), bruto=struct.pack("<%dH" % len(ops), *ops), voo=False)
        for _ in range(40):
            d.press("A", 4, 30)
        for _ in range(8):
            d.press("B", 4, 30)
        d.touch(122, 30, 8, 400)                             # menu: o cartao
        tela = foto(t, f"cartao_{n}")
        fases = [tela]                                       # as insignias giram: cinco fotos
        for k in range(1, 5):
            d.wait(13)
            fases.append(foto(t, f"cartao_{n}_giro{k}"))
        erros = []
        for i, e in enumerate(CARTAO["casas"]):
            x, y = 56 + 48 * (i % 4), 56 + 40 * (i // 4)
            r = tela[y:y + 32, x:x + 40]
            if not np.array_equal(r[2:18, 8:28], rostos[i][2:18, 8:28]):
                erros.append(f"rosto {e['lider']}")
            canto = max(int((f[y + 20:y + 31, x + 31:x + 39] != rostos[i][20:31, 31:39]).any(2).sum()) for f in fases)
            if (canto > 20) != (i < n):
                erros.append(f"insignia {e['lider']} ({canto})")
        ok &= _diz(f"jogo: cartao com {n} insignias {erros or ''}", not erros)
        d.touch(128, 96, 8, 300)                             # vira
        verso = foto(t, f"cartao_{n}_verso")
        d.touch(128, 96, 8, 300)                             # desvira
        frente = foto(t, f"cartao_{n}_volta")
        a, v, f = (c[CARTAO_DE_BAIXO] for c in (tela, verso, frente))
        ok &= _diz(f"jogo: cartao {n} vira e desvira", (a != v).any(2).mean() > 0.2 and np.array_equal(f, a))
        d.press("B", 6, 200)
        campo = foto(t, f"cartao_{n}_fechado")
        ok &= _diz(f"jogo: cartao {n} fecha para o campo", d.where() == w and not np.array_equal(campo, frente))

    print("RESULTADO capa_cartao:", "ok" if ok else "FALHOU")
    return ok


if __name__ == "__main__":
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
