#!/usr/bin/env python3
"""Teste dirigido da Route 8 original (02/12), na ROM de conteudo + provas/visual + provas/porygon (warp pelo PC do
quarto).

Casos: Route 8 -> Horizon a pe (o gatilho do portao norte de Horizon, na zona da Route 8, so empurra para baixo); o
portao fechado visto de Horizon (sem a 6a insignia o jogador volta um passo); uma escada entre patamares; os quatro
treinadores pela visao (Alan, Kiyo, Cora, Auron: vale a batalha comecar); as tres placas; os tres itens.
Uso: qa_route8.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance
from qa_route7 import andar
import lunia_mundo as L

HORIZON, ROUTE8 = 55, 15

CASOS = [
    # nome, (x, y) do GBA na Route 8, passos, lado para ler ou None, condicao
    ("route8_para_horizon", (16, 45), ["DOWN"] * 10, None, "horizon"),
    ("portao_norte_fechado", (16, 52), ["UP"] * 4, None, "portao"),
    ("escada_do_meio", (24, 14), ["UP"] * 4, None, "escada"),
    ("treinador_alan", (23, 43), ["UP"] * 2, None, "batalha"),
    ("treinador_kiyo", (18, 31), ["LEFT"] * 2, None, "batalha"),
    ("treinadora_cora", (20, 19), ["LEFT"] * 2, None, "batalha"),
    ("treinador_auron", (24, 7), ["LEFT"] * 2, None, "batalha"),
    ("placa_sul", (18, 45), [], "UP", "caixa"),
    ("placa_mirante", (7, 21), [], "RIGHT", "caixa"),
    ("placa_norte", (20, 3), [], "UP", "caixa"),
    ("item_ice_stone", (14, 10), [], "UP", "caixa"),
    ("item_never_melt_ice", (3, 21), [], "UP", "caixa"),
    ("item_hyper_potion", (29, 16), [], "UP", "caixa"),
]


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    d = v.d
    ox, oy = L.ORIGENS["Route8"]
    ok_total = True
    for nome, (x, y), passos, ler, cond in CASOS:
        v.ir(*L.gba("Route8", x, y), espera=40)
        advance(d, 3); d.wait(20)
        caixa_passo = False
        if cond == "portao":
            for p in passos:
                walk(d, [p]); d.wait(30)
                caixa_passo |= d.box_visible()
            houve = False
        else:
            houve = andar(d, passos)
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
        if cond == "horizon":
            ok = m == HORIZON
        elif cond == "portao":
            ok = caixa_passo and gy is not None and gy >= 50       # Horizon (52,2) ou abaixo: nao passou
        elif cond == "escada":
            ok = m == ROUTE8 and gy is not None and gy <= 10
        elif cond == "batalha":
            ok = houve                                   # o time do save de teste pode perder (volta para casa)
        else:
            ok = caixa
        ok_total &= ok
        print(f"{nome:26} {(m, gx, gy)} {'batalha' if houve else ''} {'caixa' if caixa or caixa_passo else ''} "
              f"{'ok' if ok else 'FALHOU'}")
    print("RESULTADO Route 8:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
