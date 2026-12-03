#!/usr/bin/env python3
"""Teste dirigido da Route 9 original (02/12), na ROM de conteudo + provas/visual + provas/porygon (warp pelo PC do
quarto).
Casos: a borda leste da Passway (setas -> casa de portao R07R0101 -> Route 9) e a volta (setas da borda oeste da Route 9
-> casa de portao -> Passway); os quatro treinadores pela visao (Joseph, Drew, Heidi, Fabian: vale a batalha comecar);
as quatro placas (oeste, leste, subestacao e a porta trancada); os tres itens (Magnet, Thunder Stone, Electric Seed).
Uso: qa_route9.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import advance
from qa_route7 import andar
import lunia_mundo as L

PASSWAY, ROUTE9, PORTAO = 422, 18, 493     # MAP_R16R0301, MAP_R10, MAP_R07R0101

CASOS = [
    # nome, mapa de inicio, (x, y) do GBA, passos, lado para ler ou None, condicao
    ("passway_para_o_portao", "Passway", (33, 18), ["RIGHT"] * 4, None, "portao"),
    ("portao_para_a_route9", "Passway", (33, 18), ["RIGHT"] * 4 + ["ESPERA"] + ["RIGHT"] * 12, None, "route9"),
    ("route9_volta_ao_portao", "Route9", (2, 18), ["LEFT"] * 4, None, "portao"),
    ("portao_volta_a_passway", "Route9", (2, 18), ["LEFT"] * 4 + ["ESPERA"] + ["LEFT"] * 12, None, "passway"),
    ("treinador_joseph", "Route9", (8, 20), ["UP"], None, "batalha"),
    ("treinador_drew", "Route9", (13, 15), ["RIGHT"] * 2, None, "batalha"),
    ("treinadora_heidi", "Route9", (30, 11), ["DOWN"] * 2, None, "batalha"),
    ("treinador_fabian", "Route9", (39, 16), ["RIGHT"] * 2, None, "batalha"),
    ("placa_oeste", "Route9", (3, 18), [], "UP", "caixa"),
    ("placa_leste", "Route9", (44, 18), [], "UP", "caixa"),
    ("placa_subestacao", "Route9", (35, 27), [], "UP", "caixa"),
    ("porta_da_subestacao", "Route9", (36, 25), [], "UP", "caixa"),
    ("item_magnet", "Route9", (5, 23), [], "UP", "caixa"),
    ("item_thunder_stone", "Route9", (33, 17), [], "UP", "caixa"),
    ("item_electric_seed", "Route9", (36, 27), [], "UP", "caixa"),
]


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    d = v.d
    ok_total = True
    for nome, mapa, (x, y), passos, ler, cond in CASOS:
        v.ir(*L.gba(mapa, x, y), espera=40)
        advance(d, 3); d.wait(20)
        houve = False
        trecho = []
        for p in passos + ["ESPERA"]:
            if p == "ESPERA":                                     # o fade do warp: os passos antes dele se perdem
                if trecho:
                    houve |= andar(d, trecho); trecho = []
                d.wait(180); continue
            trecho.append(p)
        d.wait(90)
        caixa = False
        if ler:
            d.press(ler, 4, 20); d.press("A", 4, 60); d.wait(120)
            caixa = d.box_visible()
        v.foto(f"{pasta}/{nome}.png")
        advance(d, 10); d.wait(40)
        w = d.where()
        m = w[0] if w else None
        if cond == "portao":
            ok = m == PORTAO
        elif cond == "route9":
            ok = m == ROUTE9
        elif cond == "passway":
            ok = m == PASSWAY
        elif cond == "batalha":
            ok = houve                                   # o time do save de teste pode perder (volta para casa)
        else:
            ok = caixa
        ok_total &= ok
        o = L.ORIGENS["Route9" if m == ROUTE9 else "Passway"]
        gw = (m, w[1] - o[0], w[2] - o[1]) if w and m in (ROUTE9, PASSWAY) else w
        print(f"{nome:26} {gw} {'batalha' if houve else ''} {'caixa' if caixa else ''} {'ok' if ok else 'FALHOU'}")
    print("RESULTADO Route 9:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
