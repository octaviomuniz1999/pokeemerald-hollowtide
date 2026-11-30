#!/usr/bin/env python3
"""Teste dirigido de Tradepost (30/11), na ROM de conteudo + provas/visual (warp pelo PC do quarto).

Casos (cada um com warp novo): a Route 4 leva a Tradepost a pe; as portas (Centro, Mart, casa, estacao, relembrador)
levam a um interior; as portas trancadas, as placas, os NPCs e os trocadores falam; o portao norte devolve o jogador.
Depois, numa sessao so (as flags valem de um passo para o outro): Wen pede a licenca, o operador da estacao entrega,
Wen resolve (a mensageira sai) e da a Amulet Coin; falando de novo, a fala de depois.
Uso: qa_tradepost.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance, goto
import lunia_mundo as L

TRADEPOST, ROUTE4 = 54, 38
CASOS = [
    # nome, mapa de inicio, (x, y) do GBA, passos, lado para ler ou None, condicao
    ("route4_para_tradepost", "Route4", (49, 16), ["RIGHT"] * 6, None, "tradepost"),
    ("porta_do_centro", "Tradepost", (13, 15), ["UP"] * 2, None, "interior"),
    ("porta_do_mart", "Tradepost", (20, 15), ["UP"] * 2, None, "interior"),
    ("porta_da_casa", "Tradepost", (22, 8), ["UP"] * 2, None, "interior"),
    ("porta_da_estacao", "Tradepost", (15, 8), ["UP"] * 2, None, "interior"),
    ("porta_do_relembrador", "Tradepost", (26, 29), ["UP"] * 2, None, "interior"),
    ("porta_do_quiosque", "Tradepost", (35, 8), [], "UP", "caixa"),
    ("porta_da_associacao", "Tradepost", (15, 29), [], "UP", "caixa"),
    ("placa_da_cidade", "Tradepost", (3, 16), [], "UP", "caixa"),
    ("placa_da_estacao", "Tradepost", (19, 9), [], "UP", "caixa"),
    ("placa_do_norte", "Tradepost", (25, 9), [], "UP", "caixa"),
    ("placa_do_quiosque", "Tradepost", (34, 9), [], "UP", "caixa"),
    ("placa_da_associacao", "Tradepost", (17, 29), [], "RIGHT", "caixa"),
    ("carregador", "Tradepost", (8, 23), [], "UP", "caixa"),
    ("marinheiro", "Tradepost", (35, 12), [], "RIGHT", "caixa"),
    ("fruteira", "Tradepost", (20, 17), [], "LEFT", "caixa"),
    ("operario_do_norte", "Tradepost", (27, 6), [], "UP", "caixa"),
    ("mensageira", "Tradepost", (25, 17), [], "RIGHT", "caixa"),
    ("troca_kadabra", "Tradepost", (14, 19), [], "UP", "caixa"),
    ("troca_machoke", "Tradepost", (16, 23), [], "UP", "caixa"),
    ("troca_graveler", "Tradepost", (17, 20), [], "UP", "caixa"),
    ("troca_haunter", "Tradepost", (11, 19), [], "UP", "caixa"),
    ("portao_norte", "Tradepost", (26, 4), ["UP"] * 3, None, "devolvido"),
]


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    d = v.d
    ok_total = True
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
        # a pergunta da troca (sim/nao): B responde nao
        for _ in range(10):
            d.press("B", 4, 40)
        d.wait(40)
        w = d.where()
        m = w[0] if w else None
        if cond == "tradepost":
            ok = m == TRADEPOST
        elif cond == "interior":
            ok = m not in (None, TRADEPOST, ROUTE4)
        elif cond == "devolvido":
            ok = m == TRADEPOST and caixa and w[2] - L.ORIGENS["Tradepost"][1] >= 2
        else:
            ok = caixa
        ok_total &= ok
        gw = (m, w[1] - L.ORIGENS["Tradepost"][0], w[2] - L.ORIGENS["Tradepost"][1]) if w and m == TRADEPOST else w
        print(f"{nome:24} {gw} {'caixa' if caixa else ''} {'ok' if ok else 'FALHOU'}")
    # evento da licenca, numa sessao so
    T = lambda x, y: L.gba("Tradepost", x, y)
    npcs = [T(x, y) for x, y in ((21, 25), (14, 9), (26, 17), (19, 17), (8, 22), (36, 12), (27, 5), (14, 18), (16, 22),
                                 (17, 19), (11, 18))]
    vai = lambda alvo, tag: goto(d, rom, alvo, L.CELLS, (TRADEPOST,), pasta, tag, fight_ok=False, avoid=npcs)

    def falar(lado, nome, apertos=14):
        d.press(lado, 4, 20); d.press("A", 4, 60); d.wait(150)
        c = d.box_visible()
        v.foto(f"{pasta}/{nome}.png")
        for _ in range(apertos):
            d.press("A", 4, 50)
        d.wait(90)
        return c
    v.ir(*T(21, 26), espera=40); advance(d, 3)
    e1 = falar("UP", "evento_1_wen_pede")
    vai(T(14, 10), "operador")
    e2 = falar("UP", "evento_2_operador_entrega")
    vai(T(21, 26), "wen")
    e3 = falar("UP", "evento_3_wen_resolve", apertos=24)
    w = d.where()
    m_some = w is not None and w[0] == TRADEPOST
    e4 = falar("UP", "evento_4_wen_depois")
    v.ir(*T(25, 17), espera=40); advance(d, 3)          # warp: estado salvo (a mensageira volta); so a foto
    ok = e1 and e2 and e3 and e4 and m_some
    ok_total &= ok
    print(f"{'evento_da_licenca':24} wen {e1} operador {e2} resolve {e3} depois {e4} {'ok' if ok else 'FALHOU'}")
    print("RESULTADO Tradepost:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
