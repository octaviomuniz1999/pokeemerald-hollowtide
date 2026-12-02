#!/usr/bin/env python3
"""Teste dirigido de Horizon (01/12, etapa 1), na ROM de conteudo + provas/visual + provas/porygon (warp pelo PC do
quarto; a prova liga FLAG_GOT_TRAINER_CARD, que esconde os NPCs de Celadon que saem).

Casos (cada um com warp novo): a Route 7 leva a Horizon a pe e a volta; as portas do Centro, do Mart e das tres casas
levam a um interior (a casa 3 esta na zona da Route 7); a porta do ginasio, a estacao, o Star Pavilion e o portao
norte devolvem o jogador com a fala; placas (a da cidade na zona da Route 7) e NPCs falam.
Depois, numa sessao so: a Chelsia conta da cheia e some; a porta da estacao deixa de devolver o jogador.
Uso: qa_horizon.py ROM ESTADO_DO_QUARTO PASTA   (SO_EVENTO=1: so a parte da Chelsia)
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance
import lunia_mundo as L

HORIZON, ROUTE7, ROUTE8 = 55, 17, 15
CASOS_TODOS = [
    # nome, mapa de inicio, (x, y) do GBA, passos, lado para ler ou None, condicao
    ("route7_para_horizon", "Route7", (16, 2), ["UP"] * 7, None, "horizon"),
    ("horizon_para_route7", "Horizon", (26, 40), ["DOWN"] * 6, None, "route7"),
    ("porta_do_centro", "Horizon", (7, 30), ["UP"] * 2, None, "interior"),
    ("porta_do_mart", "Horizon", (14, 30), ["UP"] * 2, None, "interior"),
    ("porta_casa_1", "Horizon", (6, 38), ["UP"] * 2, None, "interior"),
    ("porta_casa_3", "Horizon", (13, 38), ["UP"] * 2, None, "interior"),
    ("porta_casa_4", "Horizon", (47, 30), ["UP"] * 2, None, "interior"),
    ("ginasio_fechado", "Horizon", (39, 32), ["UP"] * 2, None, "devolvido"),
    ("estacao_trancada", "Horizon", (5, 18), ["UP"] * 2, None, "devolvido"),
    ("pavilhao_fechado", "Horizon", (46, 13), ["UP"] * 3, None, "devolvido"),
    ("portao_norte", "Horizon", (52, 5), ["UP"] * 4, None, "devolvido_r8"),
    ("placa_da_estacao", "Horizon", (7, 20), [], "UP", "caixa"),
    ("placa_do_pavilhao", "Horizon", (45, 14), [], "UP", "caixa"),
    ("placa_do_ginasio", "Horizon", (38, 32), [], "UP", "caixa"),
    ("placa_da_cidade", "Horizon", (25, 41), [], "LEFT", "caixa"),
    ("senhor", "Horizon", (8, 22), [], "UP", "caixa"),
    ("pescador", "Horizon", (40, 22), [], "UP", "caixa"),
    ("astronomo", "Horizon", (47, 16), [], "UP", "caixa"),
    ("menina", "Horizon", (17, 32), [], "UP", "caixa"),
    ("operario", "Horizon", (6, 20), [], "UP", "caixa"),
    ("guarda", "Horizon", (41, 31), [], "LEFT", "caixa"),
    ("mulher_do_jardim", "Horizon", (19, 38), [], "RIGHT", "caixa"),
]
CASOS = CASOS_TODOS if not __import__("os").environ.get("SO_EVENTO") else []


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    d = v.d
    ok_total = True
    ox, oy = L.ORIGENS["Horizon"]
    y7 = L.ORIGENS["Route7"][1]
    for nome, mapa, (x, y), passos, ler, cond in CASOS:
        v.ir(*L.gba(mapa, x, y), espera=40)
        advance(d, 3); d.wait(20)
        caixa = False
        for p in passos:
            walk(d, [p])
            if d.box_visible():
                caixa = True
                d.wait(60); v.foto(f"{pasta}/{nome}_fala.png")
                advance(d, 8); d.wait(60)
        d.wait(90)
        if ler:
            d.press(ler, 4, 20); d.press("A", 4, 60); d.wait(150)
            caixa = d.box_visible()
        v.foto(f"{pasta}/{nome}.png")
        advance(d, 10); d.wait(40)
        w = d.where()
        m = w[0] if w else None
        if cond == "horizon":
            ok = m in (HORIZON, ROUTE7) and w[2] < y7
        elif cond == "route7":
            ok = m == ROUTE7 and w[2] >= y7
        elif cond == "interior":
            ok = m not in (None, HORIZON, ROUTE7)
        elif cond == "devolvido":
            ok = m == HORIZON and caixa
        elif cond == "devolvido_r8":                                  # 02/12: o gatilho do portao norte esta na zona
            ok = m in (HORIZON, ROUTE8) and caixa and w[2] - oy >= 1  # da Route 8 (celula do header 15)
        else:
            ok = caixa
        ok_total &= ok
        gw = (m, w[1] - ox, w[2] - oy) if w else w
        print(f"{nome:24} {gw} {'caixa' if caixa else ''} {'ok' if ok else 'FALHOU'}")
    # a Chelsia e a porta da estacao, numa sessao so
    P = lambda x, y: L.gba("Horizon", x, y)
    v.ir(*P(24, 21), espera=40); advance(d, 3)
    d.press("UP", 4, 20); d.press("A", 4, 60); d.wait(120)
    fala = d.box_visible()
    v.foto(f"{pasta}/chelsia_1_fala.png")
    for _ in range(60):                                              # tres falas, o grito e o fade
        if not d.box_visible():
            d.wait(60)
            if not d.box_visible():
                break
        d.press("A", 4, 50)
    d.wait(120)
    v.foto(f"{pasta}/chelsia_2_depois.png")
    d.press("UP", 4, 20); d.press("A", 4, 60); d.wait(120)
    sumiu = not d.box_visible()                                      # nada mais a frente do jogador
    advance(d, 6); d.wait(30)
    # a pe ate a porta da estacao (um warp novo voltaria ao estado de antes da Chelsia): pela linha 20, onde ela estava
    walk(d, ["UP"] + ["LEFT"] * 19 + ["UP"] * 4); d.wait(120)
    trava = d.box_visible()
    w = d.where()
    v.foto(f"{pasta}/chelsia_3_estacao.png")
    livre = not trava and w is not None and w[2] - oy == 16           # pisou no gatilho e ficou
    ok = fala and sumiu and livre
    ok_total &= ok
    print(f"{'chelsia_e_estacao':24} fala {fala} sumiu {sumiu} estacao_livre {livre} {w} {'ok' if ok else 'FALHOU'}")
    print("RESULTADO Horizon:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
