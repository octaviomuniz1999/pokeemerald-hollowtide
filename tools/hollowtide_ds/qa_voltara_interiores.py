#!/usr/bin/env python3
"""Teste dirigido dos interiores de Voltara (03/12, Voltara etapa 4b), na ROM de conteudo + provas/visual +
provas/porygon (warp pelo PC do quarto direto para o mapa: 501 = MAP_T02PC0101, o Centro; 500 = MAP_T02FS0101, o Mart;
399 = MAP_T11R0501, a casa 1; 404 = MAP_T11R0801, a casa 2).

Casos (cada um com warp novo): os NPCs do GBA (Palm192_*) falam, de frente, um tile abaixo deles: no Centro, a mulher
do gerador, a viajante de Ferralia e o garoto do ROTOM; no Mart, o Expert das pilhas e o homem da Team Palm; na casa 1,
o tecnico de computadores (so fala: a TM29 do HGSS saiu); na casa 2, a moradora. O homem e a BLISSEY da casa 2 do HGSS
nao estao mais la (sem fala nos lugares deles).
Uso: qa_voltara_interiores.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, shutil, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import advance

CENTRO, MART, CASA1, CASA2 = 501, 500, 399, 404
CASOS = [
    # nome, mapa, (x, y) do jogador (um tile abaixo do NPC), espera fala?
    ("centro_gerador", CENTRO, (6, 14), True),
    ("centro_viajante", CENTRO, (14, 14), True),
    ("centro_rotom", CENTRO, (4, 18), True),
    ("mart_expert", MART, (10, 5), True),
    ("mart_team_palm", MART, (7, 10), True),
    ("casa1_tecnico", CASA1, (8, 6), True),
    ("casa2_moradora", CASA2, (2, 9), True),
    ("casa2_sem_homem", CASA2, (5, 8), False),
    ("casa2_sem_blissey", CASA2, (11, 7), False),
]


def caso(v, nome, mapa, xy, fala, pasta):
    d = v.d
    v.ir(*xy, espera=40, mapa=mapa)
    advance(d, 3); d.wait(20)
    d.press("UP", 4, 20); d.press("A", 4, 60); d.wait(150)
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
    print("RESULTADO interiores de Voltara:", "ok" if ok else "FALHOU")
    return ok


if __name__ == "__main__":
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
