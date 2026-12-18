#!/usr/bin/env python3
"""Teste dirigido da Route 12 River Bend (18/12, rota opcional, etapa 1: so o mapa), na ROM de conteudo + provas/visual
+ provas/porygon (warp pelo PC do quarto). 20 = MAP_R12 (a Route 12 de Kanto), 14 = MAP_R06 (a Route 5).

Casos: a divisa continua com a Route 5 nos dois sentidos (a estrada das linhas 14-15 da Route 12 continua o tabuado do
braco oeste da Route 5, linhas 29-30 dela; o header troca na coluna 63 do desenho, a 7a coluna da Route 12 vindo do
leste, e o jogador segue andando); o tabuado da Route 12 sobre o rio (15-18, 14-15) e o da Route 5 sobre o braco oeste
(8-11, 29-30); a agua bloqueia a pe (margens leste e oeste do rio e o rio embaixo do tabuado); as bordas oeste, norte
e sul (o enchimento de arvores e a agua seguram o jogador no ultimo tile andavel do GBA).
Eventos (treinadores, itens, placa e encontros) ficam para a etapa 2.
Uso: qa_route12.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import advance
from qa_route7 import andar
import lunia_mundo as L

ROUTE12, ROUTE5 = 20, 14

CASOS = [
    # nome, mapa de inicio, (x, y) do GBA, passos, condicao (header esperado, mapa, (x, y) esperado)
    ("divisa_route5_para_route12", "Route5", (2, 29), ["LEFT"] * 10, (ROUTE12, "Route12", (32, 14))),
    ("divisa_route12_para_route5", "Route12", (30, 15), ["RIGHT"] * 12, (ROUTE5, "Route5", (2, 30))),
    ("tabuado_da_route12", "Route12", (20, 14), ["LEFT"] * 7, (ROUTE12, "Route12", (13, 14))),
    ("tabuado_da_route5", "Route5", (14, 30), ["LEFT"] * 12, (ROUTE5, "Route5", (2, 30))),
    ("agua_margem_leste", "Route12", (19, 13), ["LEFT"] * 2, (ROUTE12, "Route12", (19, 13))),
    ("agua_margem_oeste", "Route12", (14, 13), ["RIGHT"] * 2, (ROUTE12, "Route12", (14, 13))),
    ("agua_sob_o_tabuado", "Route12", (16, 15), ["DOWN"] * 2, (ROUTE12, "Route12", (16, 15))),
    ("agua_braco_oeste_route5", "Route5", (9, 29), ["UP"] * 2, (ROUTE5, "Route5", (9, 29))),
    ("borda_oeste", "Route12", (4, 14), ["LEFT"] * 4, (ROUTE12, "Route12", (2, 14))),
    ("borda_norte", "Route12", (17, 3), ["UP"] * 5, (ROUTE12, "Route12", (17, 0))),
    ("borda_sul", "Route12", (18, 26), ["DOWN"] * 4, (ROUTE12, "Route12", (18, 28))),
]


def rel(w, mapa):
    if not w:
        return w
    o = L.ORIGENS[mapa]
    return (w[0], w[1] - o[0], w[2] - o[1])


def caso(v, nome, mapa, xy, passos, cond, pasta):
    d = v.d
    v.ir(*L.gba(mapa, *xy), espera=40)
    advance(d, 3); d.wait(20)
    andar(d, passos)
    d.wait(60)
    v.foto(f"{pasta}/{nome}.png")
    advance(d, 10); d.wait(40)
    hdr, mapa_fim, alvo = cond
    w = rel(d.where(), mapa_fim)
    ok = w is not None and w == (hdr,) + alvo
    print(f"{nome:28} {w} {'ok' if ok else 'FALHOU'}")
    return ok


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    ok_total = True
    for c in CASOS:
        ok_total &= caso(v, *c, pasta)
    print("RESULTADO Route 12:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
