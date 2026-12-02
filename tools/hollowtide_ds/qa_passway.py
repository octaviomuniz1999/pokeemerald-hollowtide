#!/usr/bin/env python3
"""Teste dirigido da Passway Village original (02/12, etapa 1), na ROM de conteudo + provas/visual + provas/porygon
(warp pelo PC do quarto).

Casos: Route 8 -> Passway a pe e a volta; as cinco portas levam ao interior certo (Centro, Mart e pousada na zona da
vila; casa da ancia e casa da familia na zona da Route 8, onde caem as linhas de baixo da vila; a da familia e uma casa
de Pewter desde a etapa 2); as saidas do Centro e das casas 2 e 3 voltam para a porta certa; a escada do guardiao fechada (o jogador volta); placas (mural, trilha, fonte termal, cidade) e NPCs.
Uso: qa_passway.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance
import lunia_mundo as L

PASSWAY, ROUTE8 = 422, 15

CASOS = [
    # nome, mapa de inicio, (x, y) do GBA, passos, lado para ler ou None, condicao
    ("route8_para_passway", "Route8", (18, 6), ["UP"] * 20, None, "passway"),
    ("passway_para_route8", "Passway", (16, 18), ["DOWN"] * 16, None, "route8"),
    ("porta_do_centro", "Passway", (5, 18), ["UP"] * 2, None, ("interior", 434)),
    ("porta_do_mart", "Passway", (11, 18), ["UP"] * 2, None, ("interior", 433)),
    ("porta_casa_1", "Passway", (23, 17), ["UP"] * 2, None, ("interior", 435)),
    ("porta_casa_2", "Passway", (23, 26), ["UP"] * 2, None, ("interior", 436)),
    ("porta_casa_3", "Passway", (5, 25), ["UP"] * 2, None, ("interior", 477)),
    ("volta_do_centro", "Passway", (5, 18), ["UP"] * 2 + ["ESPERA"] + ["DOWN"] * 2, None, ("volta", PASSWAY, 5, 16)),
    ("volta_da_casa_2", "Passway", (23, 26), ["UP"] * 2 + ["ESPERA"] + ["DOWN"] * 2, None, ("volta", ROUTE8, 23, 24)),
    ("volta_da_casa_3", "Passway", (5, 25), ["UP"] * 2 + ["ESPERA"] + ["DOWN"] * 2, None, ("volta", ROUTE8, 5, 23)),
    ("escada_fechada", "Passway", (17, 11), ["UP"] * 3, None, "escada"),
    ("placa_mural", "Passway", (14, 9), [], "UP", "caixa"),
    ("placa_trilha", "Passway", (16, 10), [], "UP", "caixa"),
    ("placa_fonte", "Passway", (27, 9), [], "UP", "caixa"),
    ("placa_cidade", "Passway", (15, 21), [], "UP", "caixa"),
    ("guardiao", "Passway", (19, 10), [], "UP", "caixa"),
    ("velho", "Passway", (3, 10), [], "UP", "caixa"),
    ("viajante", "Passway", (21, 18), [], "DOWN", "caixa"),
    ("operario", "Passway", (30, 18), [], "DOWN", "caixa"),
    ("banhista", "Passway", (29, 11), [], "UP", "caixa"),
    ("menino", "Passway", (14, 22), [], "UP", "caixa"),
]


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    d = v.d
    ox, oy = L.ORIGENS["Passway"]
    ok_total = True
    for nome, mapa, (x, y), passos, ler, cond in CASOS:
        v.ir(*L.gba(mapa, x, y), espera=40)
        advance(d, 3); d.wait(20)
        caixa_passo = False
        for p in passos:
            if p == "ESPERA":                                       # o fade da porta: os passos antes dele se perdem
                d.wait(180); continue
            walk(d, [p]); d.wait(30)
            if d.box_visible():
                caixa_passo = True
                d.wait(40); v.foto(f"{pasta}/{nome}_fala.png")
                advance(d, 8); d.wait(60)
        d.wait(90)
        caixa = False
        if ler:
            d.press(ler, 4, 20); d.press("A", 4, 60); d.wait(120)
            caixa = d.box_visible()
        v.foto(f"{pasta}/{nome}.png")
        advance(d, 10); d.wait(60)
        w = d.where()
        m = w[0] if w else None
        gx, gy = (w[1] - ox, w[2] - oy) if w else (None, None)
        if cond == "passway":
            ok = m == PASSWAY and gy is not None and gy <= 19
        elif cond == "route8":
            ok = m == ROUTE8 and gy is not None and gy >= 34       # Route 8 (y 2 ou mais)
        elif cond == "escada":
            ok = caixa_passo and m == PASSWAY and gy is not None and gy >= 9
        elif isinstance(cond, tuple) and cond[0] == "interior":     # a porta leva ao interior certo
            ok = m == cond[1]
        elif isinstance(cond, tuple):                               # saida do interior: de volta, na frente da porta
            _, mm, px, py = cond
            ok = m == mm and gx == px and gy is not None and py <= gy <= py + 2
        else:
            ok = caixa
        ok_total &= ok
        print(f"{nome:22} {(m, gx, gy)} {'caixa' if caixa or caixa_passo else ''} {'ok' if ok else 'FALHOU'}")
    print("RESULTADO Passway:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
