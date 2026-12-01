#!/usr/bin/env python3
"""Teste dirigido da Route 5 original (30/11), na ROM de conteudo + provas/visual + provas/porygon (warp pelo PC do
quarto; a prova liga a licenca de carga de Tradepost, que abre o portao norte).

Casos: Tradepost -> Route 5 pelo portao norte e a volta a pe; os quatro treinadores pela visao (Tiago, Odair, Lia,
Dudu); as placas sul e norte; os tres itens.
Uso: qa_route5.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance
from qa_route3 import batalha
import lunia_mundo as L

TRADEPOST, ROUTE5 = 54, 14


def andar(d, passos):
    """Anda e resolve encontros (fala do treinador, batalha); devolve True se houve batalha."""
    houve = False
    for p in passos:
        antes = d.where()
        walk(d, [p])
        parado = d.where() == antes
        for _ in range(20 if parado else 13):
            if d.box_visible() or not d.top_is_field():
                houve |= batalha(d)
                break
            d.wait(15)
    return houve


CASOS = [
    # nome, mapa de inicio, (x, y) do GBA, passos, lado para ler ou None, condicao
    ("tradepost_para_route5", "Tradepost", (26, 4), ["UP"] * 7, None, "route5"),
    ("route5_para_tradepost", "Route5", (20, 48), ["DOWN"] * 6, None, "tradepost"),
    ("treinador_tiago", "Route5", (21, 42), ["DOWN"] * 3, None, "batalha"),
    ("treinador_odair", "Route5", (14, 24), ["DOWN"] * 3, None, "batalha"),
    ("treinadora_lia", "Route5", (17, 2), ["DOWN"] * 3, None, "batalha"),
    ("treinador_dudu", "Route5", (38, 24), ["LEFT"] * 3, None, "batalha"),
    ("placa_sul", "Route5", (19, 49), [], "UP", "caixa"),
    ("placa_norte", "Route5", (18, 9), [], "UP", "caixa"),
    ("item_super_potion", "Route5", (13, 33), [], "UP", "caixa"),
    ("item_soft_sand", "Route5", (37, 23), [], "UP", "caixa"),
    ("item_ether", "Route5", (6, 12), [], "UP", "caixa"),
]


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    d = v.d
    ok_total = True
    for nome, mapa, (x, y), passos, ler, cond in CASOS:
        v.ir(*L.gba(mapa, x, y), espera=40)
        advance(d, 3); d.wait(20)
        houve = andar(d, passos)
        d.wait(90)
        caixa = False
        if ler:
            d.press(ler, 4, 20); d.press("A", 4, 60); d.wait(120)
            caixa = d.box_visible()
        v.foto(f"{pasta}/{nome}.png")
        advance(d, 10); d.wait(40)
        w = d.where()
        m = w[0] if w else None
        if cond == "route5":
            ok = m == ROUTE5
        elif cond == "tradepost":
            ok = m == TRADEPOST
        elif cond == "batalha":
            ok = houve and m == ROUTE5
        else:
            ok = caixa
        ok_total &= ok
        gw = (m, w[1] - L.ORIGENS["Route5"][0], w[2] - L.ORIGENS["Route5"][1]) if w and m == ROUTE5 else w
        print(f"{nome:26} {gw} {'batalha' if houve else ''} {'caixa' if caixa else ''} {'ok' if ok else 'FALHOU'}")
    print("RESULTADO Route 5:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
