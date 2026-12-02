#!/usr/bin/env python3
"""Teste dirigido dos interiores de Passway (02/12, etapa 2), na ROM de conteudo + provas/visual + provas/porygon (warp
pelo PC do quarto direto para cada interior).

Casos: os NPCs do GBA no Centro (434, o de Lavender), no Mart (433), na pousada (435, casa 1 de Lavender), na casa da
ancia (436, casa 2 de Lavender) e na casa da familia (477, casa simples de Pewter). Depois: o estalajadeiro oferece o
descanso; Sim -> tela escura, fanfarra e a fala da manha, com o jogador ainda na pousada; a saida da casa da familia
leva a Passway, na frente da porta (GBA 5,23; a celula e da Route 8).
Uso: qa_passway_interiores.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance
from qa_horizon_interiores import falas
import qa_horizon_interiores as H
import lunia_mundo as L

CENTRO, MART, POUSADA, ANCIA, FAMILIA, ROUTE8 = 434, 433, 435, 436, 477, 15
CASOS = [
    # nome, mapa, x, z (onde o jogador fica), lado para falar
    ("centro_menina", CENTRO, 11, 17, "UP"),
    ("centro_mulher", CENTRO, 12, 12, "UP"),
    ("centro_alpinista", CENTRO, 4, 18, "UP"),
    ("mart_homem", MART, 8, 8, "UP"),
    ("mart_mulher", MART, 10, 4, "UP"),
    ("pousada_estalajadeiro", POUSADA, 7, 8, "UP"),
    ("pousada_hospede", POUSADA, 5, 6, "UP"),
    ("ancia", ANCIA, 5, 6, "UP"),
    ("ancia_neta", ANCIA, 2, 6, "UP"),
    ("familia_menina", FAMILIA, 8, 6, "UP"),
    ("familia_menino", FAMILIA, 5, 6, "UP"),
    ("familia_mae", FAMILIA, 3, 6, "UP"),
]


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    d = v.d
    H.CASOS = CASOS
    ok_total = falas(v, pasta)

    # o estalajadeiro: a apresentacao, a pergunta (Sim e o padrao), a tela escura com a fanfarra e a fala da manha
    v.ir(7, 8, espera=40, mapa=POUSADA); advance(d, 3); d.wait(60)
    d.press("UP", 4, 20); d.press("A", 4, 60); d.wait(120)
    oferta = d.box_visible()
    v.foto(f"{pasta}/pousada_oferta.png")
    d.wait(150)
    d.press("A", 4, 60); d.wait(250)                     # 2a pagina da apresentacao (o texto rola devagar)
    d.press("A", 4, 60); d.wait(300)                     # a pergunta, com o Sim/Nao
    v.foto(f"{pasta}/pousada_pergunta.png")
    d.press("A", 4, 60)                                  # Sim
    escureceu = manha = False
    for _ in range(60):                                  # a caixa some (fade e fanfarra ME_ASA) e volta com a manha
        d.wait(30)
        if not d.box_visible():
            escureceu = True
        elif escureceu:
            d.wait(60)
            manha = True
            break
    v.foto(f"{pasta}/pousada_manha.png")
    advance(d, 8); d.wait(60)
    w = d.where()
    ok = oferta and manha and w is not None and w[0] == POUSADA
    ok_total &= ok
    print(f"{'pousada_descanso':28} oferta {oferta} escureceu {escureceu} manha {manha} {w} {'ok' if ok else 'FALHOU'}")

    # saida da casa da familia: de volta a Passway, na frente da porta (5,23 do GBA; zona da Route 8)
    ox, oy = L.ORIGENS["Passway"]
    v.ir(4, 6, espera=40, mapa=FAMILIA); advance(d, 3)
    walk(d, ["DOWN"] * 3); d.wait(200); advance(d, 8); d.wait(60)
    w = d.where()
    v.foto(f"{pasta}/familia_saida.png")
    ok = w is not None and w[0] == ROUTE8 and w[1] - ox == 5 and 23 <= w[2] - oy <= 25
    ok_total &= ok
    print(f"{'familia_saida':28} {w} {'ok' if ok else 'FALHOU'}")
    print("RESULTADO Passway interiores:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
