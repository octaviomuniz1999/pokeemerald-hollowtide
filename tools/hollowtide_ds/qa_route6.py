#!/usr/bin/env python3
"""Teste dirigido da Route 6 original (01/12), na ROM de conteudo + provas/visual + provas/porygon (warp pelo PC do
quarto; a prova da a 4a insignia, que abre o portao leste de Pillarton).

Casos: Pillarton -> Route 6 pelo portao leste e a volta a pe; os quatro treinadores pela visao (Ren, Mika, Sayo,
Hana); as placas oeste e leste e o santuario; os tres itens. As 6 primeiras colunas da Route 6 caem numa celula com o
header de Pillarton e
as 16 ultimas (y 0-31) numa com o de Serenia: o lado e conferido pela coordenada, nao pelo header.
Uso: qa_route6.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance
from qa_route3 import batalha
import lunia_mundo as L

PILLARTON, ROUTE6, SERENIA = 19, 29, 52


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
    ("pillarton_para_route6", "Pillarton", (51, 20), ["RIGHT"] * 7, None, "route6"),
    ("route6_para_pillarton", "Route6", (4, 20), ["LEFT"] * 7, None, "pillarton"),
    ("treinador_ren", "Route6", (24, 15), ["UP"], None, "batalha"),
    ("treinadora_mika", "Route6", (8, 21), ["UP"], None, "batalha"),
    ("treinadora_sayo", "Route6", (30, 18), ["RIGHT"], None, "batalha"),
    ("treinadora_hana", "Route6", (45, 21), ["UP"], None, "batalha"),
    ("placa_oeste", "Route6", (3, 20), [], "UP", "caixa"),
    ("placa_leste", "Route6", (50, 20), [], "UP", "caixa"),
    ("santuario", "Route6", (12, 19), [], "UP", "caixa"),
    ("item_twisted_spoon", "Route6", (22, 8), [], "UP", "caixa"),
    ("item_pp_up", "Route6", (50, 5), [], "UP", "caixa"),
    ("item_revive", "Route6", (7, 31), [], "LEFT", "caixa"),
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
        x0 = L.ORIGENS["Route6"][0]
        if cond == "route6":
            ok = m in (PILLARTON, ROUTE6) and w[1] >= x0
        elif cond == "pillarton":
            ok = m == PILLARTON and w[1] < x0
        elif cond == "batalha":
            ok = houve and m in (PILLARTON, ROUTE6, SERENIA)
        else:
            ok = caixa
        ok_total &= ok
        gw = (m, w[1] - L.ORIGENS["Route6"][0], w[2] - L.ORIGENS["Route6"][1]) if w else w
        print(f"{nome:26} {gw} {'batalha' if houve else ''} {'caixa' if caixa else ''} {'ok' if ok else 'FALHOU'}")
    print("RESULTADO Route 6:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
