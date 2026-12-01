#!/usr/bin/env python3
"""Teste dirigido de Pillarton (01/12), na ROM de conteudo + provas/visual (warp pelo PC do quarto).

Casos (cada um com warp novo): a Route 5 leva a Pillarton a pe e a volta; as portas do Centro, do Mart e da casa
(faixa sul, na zona da Route 6) levam a um interior; a porta do ginasio esta fechada antes da agua; o portao leste
devolve o jogador (sem a 4a insignia); as placas, as portas trancadas, os NPCs e as valvulas falam; a Lela provoca antes
das valvulas; os dois recrutas lutam pela visao.
Depois, numa sessao so (as flags valem de um passo para o outro): as tres valvulas, a Lela (batalha), a agua volta e a
porta do ginasio abre.
Uso: qa_pillarton.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance, goto
from qa_route4 import andar
from qa_route3 import batalha
import lunia_mundo as L

PILLARTON, ROUTE5 = 19, 14
CASOS = [
    # nome, mapa de inicio, (x, y) do GBA, passos, lado para ler ou None, condicao
    ("route5_para_pillarton", "Route5", (16, 3), ["UP"] * 6, None, "pillarton"),
    ("pillarton_para_route5", "Pillarton", (20, 40), ["DOWN"] * 7, None, "route5"),
    ("porta_do_centro", "Pillarton", (10, 17), ["UP"] * 2, None, "interior"),
    ("porta_do_mart", "Pillarton", (17, 17), ["UP"] * 2, None, "interior"),
    ("porta_da_casa", "Pillarton", (14, 35), ["UP"] * 2, None, "interior"),
    ("ginasio_fechado", "Pillarton", (43, 21), ["UP"] * 3, None, "devolvido"),
    ("portao_leste", "Pillarton", (52, 20), ["RIGHT"] * 3, None, "devolvido"),
    ("placa_do_ginasio", "Pillarton", (39, 18), [], "UP", "caixa"),
    ("placa_da_usina", "Pillarton", (41, 7), [], "UP", "caixa"),
    ("placa_da_represa", "Pillarton", (12, 12), [], "UP", "caixa"),
    ("placa_da_cidade", "Pillarton", (18, 38), [], "UP", "caixa"),
    ("porta_da_usina", "Pillarton", (47, 8), [], "UP", "caixa"),
    ("porta_casa_2", "Pillarton", (35, 35), [], "UP", "caixa"),
    ("porta_casa_3", "Pillarton", (46, 35), [], "UP", "caixa"),
    ("senhor_do_canal", "Pillarton", (19, 21), [], "LEFT", "caixa"),
    ("moca_do_jardim", "Pillarton", (34, 25), [], "DOWN", "caixa"),
    ("menina", "Pillarton", (13, 20), [], "UP", "caixa"),
    ("fa_do_ginasio", "Pillarton", (48, 22), [], "UP", "caixa"),
    ("tchum", "Pillarton", (23, 37), [], "UP", "caixa"),
    ("valvula_1", "Pillarton", (16, 7), [], "UP", "caixa"),
    ("lela_provoca", "Pillarton", (47, 9), ["UP"], "RIGHT", "caixa"),
    ("recruta_1", "Pillarton", (19, 9), ["UP"] * 2, None, "batalha"),
    ("recruta_2", "Pillarton", (30, 6), ["DOWN"] * 2, None, "batalha"),
]


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    d = v.d
    ok_total = True
    oy = L.ORIGENS["Pillarton"][1]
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
        if cond == "pillarton":                          # a faixa sul (y >= 32) tem o header da Route 5
            ok = m in (PILLARTON, ROUTE5) and w[2] < L.ORIGENS["Route5"][1]
        elif cond == "route5":
            ok = m == ROUTE5 and w[2] >= L.ORIGENS["Route5"][1]
        elif cond == "interior":
            ok = m not in (None, PILLARTON, ROUTE5)
        elif cond == "devolvido":
            ok = m in (PILLARTON, ROUTE5) and caixa
        elif cond == "batalha":
            ok = houve
        else:
            ok = caixa
        ok_total &= ok
        gw = (m, w[1] - L.ORIGENS["Pillarton"][0], w[2] - oy) if w else w
        print(f"{nome:24} {gw} {'caixa' if caixa else ''}{'batalha' if houve else ''} {'ok' if ok else 'FALHOU'}")
    # evento da represa, numa sessao so
    P = lambda x, y: L.gba("Pillarton", x, y)
    npcs = [P(22, 7), P(33, 8), P(48, 8)]
    vai = lambda alvo, tag: goto(d, rom, alvo, L.CELLS, (PILLARTON,), pasta, tag, fight_ok=True, avoid=npcs)

    def falar(lado, nome, apertos=10):
        d.press(lado, 4, 20); d.press("A", 4, 60); d.wait(120)
        c = d.box_visible()
        v.foto(f"{pasta}/{nome}.png")
        for _ in range(apertos):
            d.press("A", 4, 50)
        d.wait(60)
        return c
    v.ir(*P(16, 8), espera=40); advance(d, 3)
    vai(P(16, 7), "v1"); v1 = falar("UP", "evento_1_valvula1")
    # pela linha 8 ate passar o recruta 1 (ele olha a linha 7 para a esquerda); a linha 7 ate a valvula 3 (o recruta 2
    # olha a linha 8); a linha 7 e depois a 8 ate a Lela
    for alvo in ((16, 8), (21, 8), (25, 8), (26, 7)):
        vai(P(*alvo), "v2")
    v2 = falar("UP", "evento_2_valvula2")
    vai(P(36, 7), "v3"); v3 = falar("UP", "evento_3_valvula3_todas")
    for alvo in ((43, 7), (43, 8), (47, 8)):
        vai(P(*alvo), "lela")
    d.press("RIGHT", 4, 20); d.press("A", 4, 60)
    luta = False
    for _ in range(40):
        if d.box_visible() or not d.top_is_field():
            luta = batalha(d, 1500)
            break
        d.wait(15)
    d.wait(120); v.foto(f"{pasta}/evento_4_agua_volta.png")
    advance(d, 12); d.wait(60)
    vai(P(43, 19), "porta_ginasio")
    walk(d, ["UP"] * 2); d.wait(200)
    w = d.where()
    v.foto(f"{pasta}/evento_5_ginasio_aberto.png")
    aberto = w is not None and w[0] not in (PILLARTON, ROUTE5)
    ok = v1 and v2 and v3 and luta and aberto
    ok_total &= ok
    print(f"{'evento_da_represa':24} valvulas {v1} {v2} {v3} lela {luta} ginasio {aberto} {w} {'ok' if ok else 'FALHOU'}")
    print("RESULTADO Pillarton:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
