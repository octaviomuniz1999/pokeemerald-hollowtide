#!/usr/bin/env python3
"""Rostos dos lideres de Lunia no Trainer Card (LEAGUE BADGES), so com arte oficial tirada das ROMs no build.

HeartGold, NARC a/0/4/9: pecas 4bpp no membro 43, paleta no 28, telas 51 (Johto) e 52 (Johto e Kanto). Cada rosto sao
5x4 pecas com um banco de paleta; a tela 52 tem os 16 rostos, e dela saem as pecas e o banco certo de cada um. As oito
casas (ordem das insignias 0..7) passam a apontar para o rosto de cartao.json; o verso, as insignias (sprites) e a
parte de Kanto nao mudam.

Rostos do Platinum (graphic/trainer_case.narc, membro 30, 8bpp, paleta do membro 13: a unica com os rostos dos oito
lideres), no mesmo tamanho e moldura dos do HeartGold, sem redesenho nem escala:
  - recorte de 38x30 do quadro de 40x40 (colunas 1..38, a partir de "linha"), sem a borda do Platinum;
  - fundo e moldura: os do cartao do HeartGold (o que e comum aos 16 rostos);
  - contorno do Platinum (a cor da borda dele e os cinzas ate 15/31) = contorno preto do cartao; pele e branco = os tons do cartao quando quase iguais
    (ate 3 niveis em 31 por canal); cabelo, olhos e roupa = as cores do Platinum. Se passarem das 9 vagas do banco, as
    duas cores mais proximas viram a mais usada das duas;
  - cada um ganha um banco livre da paleta (12 e 13) e as pecas de um rosto de Johto que saiu (Falkner e Chuck).
Sem a ROM do Platinum entra o rosto "reserva" do HeartGold e o build avisa. Nenhum grafico fica no repositorio.

Uso: cartao.py apply ROM.nds cartao.json [--platinum ARQ] [--rom-hg ROM_HEARTGOLD]
"""
import argparse
import json
import struct

import ndspy.lz10
import ndspy.narc
import ndspy.rom
import numpy as np

from sdat_musica import achar_platinum

NARC, PECAS, PALETA, TELA_JOHTO, TELA_DUAS = "a/0/4/9", 43, 28, 51, 52
PL_NARC, PL_PECAS, PL_PALETA = "graphic/trainer_case.narc", 30, 13
ROSTOS = ("falkner", "bugsy", "whitney", "morty", "chuck", "jasmine", "pryce", "clair",
          "brock", "misty", "surge", "erika", "janine", "sabrina", "blaine", "blue")
COLUNAS = (7, 13, 19, 25)
LINHAS_DUAS, LINHAS_JOHTO = (3, 8, 14, 19), (7, 12)          # linha (em pecas) de cada fileira de rostos
BANCOS_NOVOS, VAGAS_EMPRESTADAS = (12, 13), ("falkner", "chuck")
MOLDURA, FUNDO = 0xF, 0xB                                    # branco e sombra do cartao
COMUNS = (0xB, 0xC, 0xD, 0xE, 0xF)                           # sombra, pele (3 tons) e branco: iguais em todo banco
PRETO = 1
CINZA = 15                                                   # Platinum: canal maximo de um cinza de contorno
VAGAS_COR = tuple(range(2, 11))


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


def entradas(tela, col, lin):
    """As 20 entradas (5x4 pecas) do rosto que comeca na peca (col, lin)."""
    return [struct.unpack_from("<H", tela, 0x24 + 2 * (32 * (lin + y) + col + x))[0] for y in range(4) for x in range(5)]


def grava_entradas(tela, col, lin, ent):
    for k, e in enumerate(ent):
        struct.pack_into("<H", tela, 0x24 + 2 * (32 * (lin + k // 5) + col + k % 5), e)


def rosto(pecas, ent):
    """Indices 32x40 de um rosto."""
    img = np.zeros((32, 40), np.uint8)
    for k, e in enumerate(ent):
        t = pecas[e & 0x3FF]
        t = t[:, ::-1] if e & 0x400 else t
        t = t[::-1] if e & 0x800 else t
        img[k // 5 * 8:k // 5 * 8 + 8, k % 5 * 8:k % 5 * 8 + 8] = t
    return img


def originais(tela_duas):
    """nome -> entradas, lidas da tela 52 sem alteracao."""
    return {n: entradas(tela_duas, COLUNAS[i % 4], LINHAS_DUAS[i // 4]) for i, n in enumerate(ROSTOS)}


def molde(pecas, orig):
    """Fundo e moldura dos rostos do cartao: branco; no anel de sombra (a 1 ponto da borda), o que for mais comum, branco
    ou sombra, nos 16 rostos."""
    todos = np.stack([rosto(pecas, orig[n]) for n in ROSTOS])
    sombra, branco = (todos == FUNDO).sum(0), (todos == MOLDURA).sum(0)
    anel = np.zeros((32, 40), bool)
    anel[1, 1:39] = anel[30, 1:39] = anel[1:31, 1] = anel[1:31, 38] = True
    return np.where(anel & (sombra > branco), FUNDO, MOLDURA).astype(np.uint8)


def _dist(a, b):
    return max(abs((a >> s & 31) - (b >> s & 31)) for s in (0, 5, 10))


def rosto_platinum(rom_pl, esp, base, comuns):
    """(indices 32x40, banco de 16 cores) de um rosto do Platinum sobre o molde do cartao."""
    narc = ndspy.narc.NARC(rom_pl.getFileByName(PL_NARC))
    (dt, _), (dp, _) = _abre(bytes(narc.files[PL_PECAS])), _abre(bytes(narc.files[PL_PALETA]))
    t = np.frombuffer(bytes(dt), np.uint8, struct.unpack_from("<I", dt, 0x28)[0], 0x30).reshape(-1, 8, 8)
    assert len(t) == 256, "cartao: pecas do Platinum inesperadas"
    folha = t.reshape(16, 16, 8, 8).swapaxes(1, 2).reshape(128, 128)
    pal = np.frombuffer(bytes(dp), "<u2", 256, 0x28)
    x, y = esp["quadro"]
    quadro = folha[y:y + 40, x:x + 40]
    fundo = int(np.bincount(quadro[1:39, 1]).argmax())                       # a coluna de dentro da borda
    traco = int(quadro[0, 20])                                               # a cor da borda e tambem a do contorno
    linha = esp["linha"]
    corte = quadro[linha:linha + 30, 1:39]
    cinza = {v for v in set(corte.ravel().tolist()) if max(int(pal[v]) >> s & 31 for s in (0, 5, 10)) <= CINZA}
    destino, livres = {}, {}
    for v in sorted(set(corte.ravel().tolist()) - {fundo}):
        cor = int(pal[v])
        perto = min(COMUNS, key=lambda i: _dist(cor, comuns[i]))
        if v == traco or v in cinza:
            destino[v] = PRETO
        elif _dist(cor, comuns[perto]) <= 3:
            destino[v] = perto
        else:
            livres.setdefault(cor, []).append(v)
    cores = {c: (int(np.isin(corte, vs).sum()), vs) for c, vs in livres.items()}
    while len(cores) > len(VAGAS_COR):                                       # junta as duas mais proximas
        a, b = min(((a, b) for a in cores for b in cores if a < b),
                   key=lambda p: (sum(((p[0] >> s & 31) - (p[1] >> s & 31)) ** 2 for s in (0, 5, 10)), p))
        if cores[a][0] < cores[b][0]:
            a, b = b, a
        n, vs = cores.pop(b)
        cores[a] = (cores[a][0] + n, cores[a][1] + vs)
    banco = [comuns[0], 0] + [0] * 9 + [comuns[i] for i in COMUNS]
    for vaga, (cor, (_, vs)) in zip(VAGAS_COR, sorted(cores.items())):
        banco[vaga] = cor
        destino.update({v: vaga for v in vs})
    img = base.copy()
    for yy in range(30):
        for xx in range(38):
            v = int(corte[yy, xx])
            if v in destino:
                img[yy + 1, xx + 1] = destino[v]
    return img, banco


def apply(rom_path, json_path, platinum=None, rom_hg=None):
    cfg = json.load(open(json_path, encoding="utf-8"))
    rom = ndspy.rom.NintendoDSRom.fromFile(rom_path)
    narc = ndspy.narc.NARC(rom.getFileByName(NARC))
    abertos = {i: _abre(bytes(narc.files[i])) for i in (PECAS, PALETA, TELA_JOHTO, TELA_DUAS)}
    dpec, dpal, t1, t2 = (abertos[i][0] for i in (PECAS, PALETA, TELA_JOHTO, TELA_DUAS))
    pecas = pecas4(dpec)
    assert len(pecas) == 1024 and len(dpal) == 0x28 + 512, "cartao: a/0/4/9 inesperado"
    orig = originais(t2)
    for i, n in enumerate(ROSTOS[:8]):
        assert entradas(t1, COLUNAS[i % 4], LINHAS_JOHTO[i // 4]) == orig[n], "cartao: tela 51 inesperada (ja aplicado?)"
    assert not any(dpal[0x28 + 32 * b:0x28 + 32 * b + 32] != bytes(32) for b in BANCOS_NOVOS), "cartao: banco ocupado"
    comuns = struct.unpack_from("<16H", dpal, 0x28 + 32 * 3)
    base = molde(pecas, orig)
    pl_path = achar_platinum(platinum, rom_hg)
    pl = ndspy.rom.NintendoDSRom.fromFile(pl_path) if pl_path else None
    assert len(cfg["casas"]) == 8, "cartao: sao oito casas"
    usados_pl, novas = 0, []
    for e in cfg["casas"]:
        if "platinum" not in e:
            novas.append(orig[e["rosto"]])
        elif pl is None:
            print(f"cartao: AVISO: sem a ROM do Platinum; {e['lider']} fica com o rosto de {e['reserva']} do HeartGold")
            novas.append(orig[e["reserva"]])
        else:
            img, banco = rosto_platinum(pl, e["platinum"], base, comuns)
            b = BANCOS_NOVOS[usados_pl]
            ent = [(v & 0x3FF) | b << 12 for v in orig[VAGAS_EMPRESTADAS[usados_pl]]]
            usados_pl += 1
            for k, v in enumerate(ent):
                p = img[k // 5 * 8:k // 5 * 8 + 8, k % 5 * 8:k % 5 * 8 + 8].ravel()
                o = 0x30 + 32 * (v & 0x3FF)
                dpec[o:o + 32] = bytes((p[0::2] | p[1::2] << 4).tolist())
            struct.pack_into("<16H", dpal, 0x28 + 32 * b, *banco)
            novas.append(ent)
    for i, ent in enumerate(novas):
        grava_entradas(t1, COLUNAS[i % 4], LINHAS_JOHTO[i // 4], ent)
        grava_entradas(t2, COLUNAS[i % 4], LINHAS_DUAS[i // 4], ent)
    for i, (d, comp) in abertos.items():
        narc.files[i] = _fecha(d, comp)
    rom.setFileByName(NARC, narc.save())
    rom.saveToFile(rom_path)
    print("cartao: " + ", ".join(f"{e['lider']}={e['rosto'] if pl or 'platinum' not in e else e['reserva']}"
                                 for e in cfg["casas"]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["apply"])
    ap.add_argument("rom")
    ap.add_argument("json")
    ap.add_argument("--platinum")
    ap.add_argument("--rom-hg")
    a = ap.parse_args()
    apply(a.rom, a.json, a.platinum, a.rom_hg)
