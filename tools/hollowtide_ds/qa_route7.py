#!/usr/bin/env python3
"""Teste dirigido da Route 7 original (01/12), na ROM de conteudo + provas/visual + provas/porygon (warp pelo PC do
quarto).

Casos: Route 7 -> Serenia a pe (o portao norte de Serenia so barra quem sobe sem a 5a insignia); os quatro
treinadores pela visao (Henry, Connie, Celia, Colin); as placas sul, norte e do Moon Circle; os tres itens.
Uso: qa_route7.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance
from qa_route3 import batalha
import lunia_mundo as L

SERENIA, ROUTE7 = 52, 17


def andar(d, passos):
    """Anda e resolve encontros (fala do treinador, batalha); devolve True se houve batalha."""
    houve = False
    for p in passos:
        antes = d.where()
        walk(d, [p])
        parado = d.where() == antes
        for _ in range(40):                              # treinadores de visao longa andam ate o jogador antes de falar
            if d.box_visible() or not d.top_is_field():
                houve |= batalha(d)
                break
            d.wait(15)
    return houve


CASOS = [
    # nome, mapa de inicio, (x, y) do GBA, passos, lado para ler ou None, condicao
    ("route7_para_serenia", "Route7", (20, 52), ["DOWN"] * 6, None, "serenia"),
    ("treinador_henry", "Route7", (17, 22), ["LEFT"], None, "batalha"),
    ("treinadora_connie", "Route7", (17, 32), ["UP"] * 2, None, "batalha"),
    ("treinadora_celia", "Route7", (22, 47), ["UP"] * 2, None, "batalha"),
    ("treinador_colin", "Route7", (28, 15), ["UP"], None, "batalha"),
    ("placa_sul", "Route7", (22, 53), [], "UP", "caixa"),
    ("placa_norte", "Route7", (18, 4), [], "UP", "caixa"),
    ("placa_do_circulo", "Route7", (24, 15), [], "RIGHT", "caixa"),
    ("item_moon_stone", "Route7", (29, 12), [], "UP", "caixa"),
    ("item_pixie_plate", "Route7", (32, 31), [], "UP", "caixa"),
    ("item_mystic_water", "Route7", (4, 48), [], "UP", "caixa"),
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
        if cond == "serenia":
            ok = m == SERENIA
        elif cond == "batalha":
            ok = houve and m == ROUTE7
        else:
            ok = caixa
        ok_total &= ok
        gw = (m, w[1] - L.ORIGENS["Route7"][0], w[2] - L.ORIGENS["Route7"][1]) if w else w
        print(f"{nome:26} {gw} {'batalha' if houve else ''} {'caixa' if caixa else ''} {'ok' if ok else 'FALHOU'}")
    print("RESULTADO Route 7:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
