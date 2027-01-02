#!/usr/bin/env python3
"""Teste dirigido dos interiores de Tidemouth (09/12), na ROM de conteudo + provas/visual + provas/porygon (warp pelo
PC do quarto direto para o mapa: 508 = MAP_T09PC0101, o Centro; 474 = MAP_T03FS0101, o Mart; 472 = MAP_T03R0201, o
motel; 497 = MAP_T02R0201, a casa 2; 235 = MAP_T24R0701, a casa 4).

Casos (cada um com warp novo): os NPCs do GBA (Palm202_*) falam, de frente: no Centro, o velho, a moca e a menina (objeto
novo, script 003 do overlay 0816); no Mart, o homem da capa de chuva e o senhor do barco; no motel, o dono; na casa 2, a
moradora do WAILMER; na casa 4, o morador e a moradora. O NIDORAN do motel, a menina da casa 2 e a menininha da casa 4
do HGSS nao estao mais la (sem fala nos lugares deles).
Uso: qa_tidemouth_interiores.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, shutil, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import advance

CENTRO, MART, MOTEL, CASA2, CASA4 = 508, 474, 472, 497, 235
CASOS = [
    # nome, mapa, (x, y) do jogador, lado para falar, espera fala?
    ("centro_velho", CENTRO, (10, 18), "RIGHT", True),
    ("centro_moca", CENTRO, (6, 16), "UP", True),
    ("centro_menina", CENTRO, (4, 18), "UP", True),
    ("mart_capa_de_chuva", MART, (6, 10), "UP", True),
    ("mart_senhor_do_barco", MART, (10, 10), "UP", True),
    ("motel_dono", MOTEL, (4, 6), "UP", True),
    ("motel_sem_nidoran", MOTEL, (3, 6), "UP", False),
    ("casa2_moradora", CASA2, (5, 7), "UP", True),
    ("casa2_sem_menina", CASA2, (8, 7), "UP", False),
    ("casa4_morador", CASA4, (5, 6), "UP", True),
    ("casa4_moradora", CASA4, (8, 8), "UP", True),
    ("casa4_sem_menininha", CASA4, (1, 5), "UP", False),
]


def caso(v, nome, mapa, xy, lado, fala, pasta):
    d = v.d
    v.ir(*xy, espera=40, mapa=mapa)
    advance(d, 3); d.wait(20)
    d.press(lado, 4, 20); d.press("A", 4, 60); d.wait(150)
    caixa = d.box_visible()
    v.foto(f"{pasta}/{nome}.png")
    advance(d, 10); d.wait(90)
    w = d.where()
    ok = caixa == fala and w is not None and w[0] == mapa
    print(f"{nome:20} {w} {'caixa' if caixa else ''} {'ok' if ok else 'FALHOU'}")
    return ok


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    ok = True
    for c in CASOS:
        ok &= caso(v, *c, pasta)
    print("RESULTADO interiores de Tidemouth:", "ok" if ok else "FALHOU")
    return ok


if __name__ == "__main__":
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
