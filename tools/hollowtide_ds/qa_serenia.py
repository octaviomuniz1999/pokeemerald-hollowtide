#!/usr/bin/env python3
"""Teste dirigido de Serenia (01/12), na ROM de conteudo + provas/visual + provas/porygon (warp pelo PC do quarto; a
prova liga FLAG_GOT_TRAINER_CARD, que esconde os NPCs de Cerulean que saem, e da a 4a insignia).

Casos (cada um com warp novo): a Route 6 leva a Serenia a pe e a volta; as portas do Centro, do Mart e das tres casas
levam a um interior; a porta do ginasio esta fechada antes do santuario; o portao norte devolve o jogador (sem a 5a
insignia); placas, altar, NPCs e a pedra de ilusao (firme antes da Jade) falam.
Depois, numa sessao so: a Jade, as tres pedras somem, o fragmento, o altar e a porta do ginasio abre.
Uso: qa_serenia.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance, goto
from qa_route4 import andar
from qa_route3 import batalha
import lunia_mundo as L

SERENIA, ROUTE6 = 52, 29
CASOS = [
    # nome, mapa de inicio, (x, y) do GBA, passos, lado para ler ou None, condicao
    ("route6_para_serenia", "Route6", (49, 20), ["RIGHT"] * 7, None, "serenia"),
    ("serenia_para_route6", "Serenia", (3, 21), ["LEFT"] * 6, None, "route6"),
    ("porta_do_centro", "Serenia", (6, 18), ["UP"] * 2, None, "interior"),
    ("porta_do_mart", "Serenia", (12, 18), ["UP"] * 2, None, "interior"),
    ("porta_casa_1", "Serenia", (7, 31), ["UP"] * 2, None, "interior"),
    ("porta_casa_2", "Serenia", (15, 31), ["UP"] * 2, None, "interior"),
    ("porta_casa_3", "Serenia", (31, 31), ["UP"] * 2, None, "interior"),
    ("ginasio_fechado", "Serenia", (33, 20), ["UP"] * 2, None, "devolvido"),
    ("portao_norte", "Serenia", (38, 3), ["UP"] * 3, None, "devolvido"),
    ("placa_da_cidade", "Serenia", (3, 20), [], "UP", "caixa"),
    ("placa_do_ginasio", "Serenia", (32, 20), [], "UP", "caixa"),
    ("placa_da_fonte", "Serenia", (24, 10), [], "UP", "caixa"),
    ("altar_vazio", "Serenia", (21, 7), [], "UP", "caixa"),
    ("senhora", "Serenia", (10, 25), [], "UP", "caixa"),
    ("guarda", "Serenia", (36, 22), [], "UP", "caixa"),
    ("jardineiro_antes", "Serenia", (13, 34), [], "UP", "caixa"),
    ("menina", "Serenia", (28, 23), [], "UP", "caixa"),
    ("pedra_firme", "Serenia", (21, 17), [], "UP", "caixa"),
]


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    d = v.d
    ok_total = True
    oy = L.ORIGENS["Serenia"][1]
    for nome, mapa, (x, y), passos, ler, cond in CASOS:
        v.ir(*L.gba(mapa, x, y), espera=40)
        advance(d, 3); d.wait(20)
        caixa = False
        houve = False
        for p in passos:
            antes = d.where()
            walk(d, [p])
            if d.box_visible() and cond != "batalha":
                caixa = True
                d.wait(60); v.foto(f"{pasta}/{nome}_fala.png")
                advance(d, 8); d.wait(60)
            elif cond == "batalha":
                for _ in range(20 if d.where() == antes else 13):
                    if d.box_visible() or not d.top_is_field():
                        houve |= batalha(d)
                        break
                    d.wait(15)
        d.wait(90)
        if ler:
            d.press(ler, 4, 20); d.press("A", 4, 60); d.wait(150)
            caixa = d.box_visible()
        v.foto(f"{pasta}/{nome}.png")
        advance(d, 10); d.wait(40)
        w = d.where()
        m = w[0] if w else None
        x0 = L.ORIGENS["Serenia"][0]
        if cond == "serenia":
            ok = m in (SERENIA, ROUTE6) and w[1] >= x0
        elif cond == "route6":
            ok = m in (SERENIA, ROUTE6) and w[1] < x0
        elif cond == "interior":
            ok = m not in (None, SERENIA, ROUTE6)
        elif cond == "devolvido":
            ok = m == SERENIA and caixa
        elif cond == "batalha":
            ok = houve
        else:
            ok = caixa
        ok_total &= ok
        gw = (m, w[1] - L.ORIGENS["Serenia"][0], w[2] - oy) if w else w
        print(f"{nome:24} {gw} {'caixa' if caixa else ''}{'batalha' if houve else ''} {'ok' if ok else 'FALHOU'}")
    # evento do santuario, numa sessao so
    P = lambda x, y: L.gba("Serenia", x, y)

    def falar(lado, nome, apertos=10):
        d.press(lado, 4, 20); d.press("A", 4, 60); d.wait(120)
        c = d.box_visible()
        v.foto(f"{pasta}/{nome}.png")
        for _ in range(apertos):
            d.press("A", 4, 50)
        for _ in range(40):                                          # falas longas (a Jade): ate a caixa fechar
            if not d.box_visible():
                break
            d.press("A", 4, 50)
        d.wait(60)
        return c
    v.ir(*P(24, 20), espera=40); advance(d, 3)
    jade = falar("UP", "evento_1_jade", 14)
    walk(d, ["LEFT"] * 3 + ["UP"] * 3); d.wait(30)                 # (21,17), de frente para a pedra de baixo
    pedras = []
    for k in range(3):
        pedras.append(falar("UP", f"evento_2_pedra{k + 1}"))
        walk(d, ["UP"] * 3); d.wait(30)
    w_pedras = d.where()
    frag = falar("UP", "evento_3_fragmento")                         # em (21,9), o fragmento em (21,8)
    walk(d, ["UP"] * 2); d.wait(30)                                  # (21,7), o altar em (21,6)
    altar = falar("UP", "evento_4_altar", 16)
    walk(d, ["DOWN"] * 13 + ["RIGHT"] * 12 + ["UP"] * 3); d.wait(200)
    w = d.where()
    v.foto(f"{pasta}/evento_5_ginasio_aberto.png")
    aberto = w is not None and w[0] not in (SERENIA, ROUTE6)
    passou = w_pedras is not None and w_pedras[2] - oy == 9          # parou diante do fragmento (21,8)
    ok = jade and all(pedras) and passou and frag and altar and aberto
    ok_total &= ok
    print(f"{'evento_do_santuario':24} jade {jade} pedras {pedras} passou {passou} fragmento {frag} altar {altar} "
          f"ginasio {aberto} {w} {'ok' if ok else 'FALHOU'}")
    print("RESULTADO Serenia:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
