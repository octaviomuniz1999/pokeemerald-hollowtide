#!/usr/bin/env python3
"""Teste dirigido da Route 13 original (02/12), na ROM de conteudo + provas/visual + provas/porygon (warp pelo PC do
quarto).

Casos: Route 13 -> Route 7 a pe (a estrada atravessa a coluna de celulas 7, dividida entre as duas rotas); os tres
treinadores pela visao (Luna, Kaio, Raul: vale a batalha comecar; o time do save
de teste perde para a Luna e o Raul e volta para casa); a placa oeste (zona da Route 7, celula 7,10); os tres itens (a Spell Tag na
zona da Route 7, a Dusk Stone e o Big Mushroom na da Route 24).
Uso: qa_route13.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import advance
from qa_route7 import andar
import lunia_mundo as L

ROUTE7, ROUTE13 = 17, 28

CASOS = [
    # nome, (x, y) do GBA na Route 13, passos, lado para ler ou None, condicao
    ("route13_para_route7", (3, 16), ["LEFT"] * 10, None, "route7"),
    ("treinadora_luna", (26, 6), ["DOWN"] * 2, None, "batalha"),
    ("treinador_kaio", (9, 20), ["UP"] * 2, None, "batalha"),
    ("treinador_raul", (25, 25), ["UP"] * 2, None, "batalha"),
    ("placa_oeste", (2, 16), [], "UP", "caixa"),
    ("item_spell_tag", (19, 15), [], "UP", "caixa"),
    ("item_dusk_stone", (36, 16), [], "UP", "caixa"),
    ("item_big_mushroom", (7, 24), [], "UP", "caixa"),
]


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    d = v.d
    ok_total = True
    for nome, (x, y), passos, ler, cond in CASOS:
        v.ir(*L.gba("Route13", x, y), espera=40)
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
        if cond == "route7":
            ok = m == ROUTE7
        elif cond == "batalha":
            ok = houve                                   # o time do save de teste pode perder (volta para casa)
        else:
            ok = caixa
        ok_total &= ok
        gw = (m, w[1] - L.ORIGENS["Route13"][0], w[2] - L.ORIGENS["Route13"][1]) if w else w
        print(f"{nome:26} {gw} {'batalha' if houve else ''} {'caixa' if caixa else ''} {'ok' if ok else 'FALHOU'}")
    print("RESULTADO Route 13:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
