#!/usr/bin/env python3
"""Teste dirigido da estacao do lago de Horizon (01/12, etapa 2), na ROM de conteudo + provas/visual + provas/porygon
(warp pelo PC do quarto direto para o Rocket Hideout B1F, mapa 247 = MAP_D35R0102).

Casos (cada um com warp novo): a escada da entrada leva a Horizon, na frente da estacao; a Chelsia fala; cada recruta
luta pela visao (um passo para dentro da linha dele); o terminal antes de tudo pede o resto.
Depois, numa sessao so: os tres amplificadores (Sim), o MARILL e o PSYDUCK soltos, o terminal mostra o registro e o
lago volta (FLAG_HT_HORIZON_DONE): saindo, a porta do ginasio de Horizon nao devolve mais o jogador.
Uso: qa_horizon_estacao.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance, goto
from qa_route3 import batalha
import lunia_mundo as L

ESTACAO, HORIZON, MATRIZ, CELULAS = 247, 55, 53, [(0, 0), (1, 0)]
CASOS = [
    # nome, (x, y) no interior, passos, lado para ler ou None, condicao
    ("saida", (50, 4), ["RIGHT"] * 2, None, "horizon"),          # escada: um passo nela e outro para a direita
    ("chelsia", (48, 4), [], "UP", "caixa"),
    ("terminal_antes", (37, 22), [], "UP", "caixa"),
    ("recruta_1", (34, 4), ["LEFT"] * 2, None, "batalha"),
    ("recruta_2", (39, 12), ["DOWN"], None, "batalha"),
    ("recruta_3", (25, 21), ["DOWN"], None, "batalha"),
]


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    d = v.d
    ok_total = True
    ox, oy = L.ORIGENS["Horizon"]
    for nome, (x, y), passos, ler, cond in CASOS:
        v.ir(x, y, espera=40, mapa=ESTACAO)
        advance(d, 3); d.wait(20)
        houve = False
        for p in passos:
            antes = d.where()
            walk(d, [p])
            if cond == "batalha":
                for _ in range(20 if d.where() == antes else 13):
                    if d.box_visible() or not d.top_is_field():
                        houve |= batalha(d)
                        break
                    d.wait(15)
        d.wait(150 if cond == "horizon" else 90)
        caixa = False
        if ler:
            d.press(ler, 4, 20); d.press("A", 4, 60); d.wait(150)
            caixa = d.box_visible()
        v.foto(f"{pasta}/{nome}.png")
        advance(d, 10); d.wait(40)
        w = d.where()
        m = w[0] if w else None
        if cond == "horizon":
            # a escada do HGSS da um passo na direcao dela ao chegar: o jogador sai no degrau ao lado da porta (6,15)
            ok = m == HORIZON and w[1] - ox in (5, 6) and w[2] - oy in (15, 16, 17)
        elif cond == "batalha":
            ok = houve
        else:
            ok = caixa
        ok_total &= ok
        print(f"{nome:16} {w} {'caixa' if caixa else ''}{'batalha' if houve else ''} {'ok' if ok else 'FALHOU'}")

    # o evento inteiro, numa sessao so
    def ler(lado, nome, sim=False):
        d.press(lado, 4, 20); d.press("A", 4, 60); d.wait(120)
        c = d.box_visible()
        v.foto(f"{pasta}/{nome}.png")
        if sim:
            for _ in range(6):                                       # a pergunta: A ate o menu, A no "Sim"
                d.press("A", 4, 60)
        for _ in range(40):
            if not d.box_visible():
                d.wait(40)
                if not d.box_visible():
                    break
            d.press("A", 4, 50)
        d.wait(60)
        return c
    lugares = [("amp_1", (19, 10), "UP", True), ("amp_2", (50, 21), "UP", True), ("amp_3", (41, 22), "UP", True),
               ("psyduck", (27, 22), "LEFT", False), ("marill", (25, 23), "LEFT", False),   # fora da visao do recruta 3
               ("terminal", (37, 22), "UP", False)]
    v.ir(19, 10, espera=40, mapa=ESTACAO); advance(d, 3)
    res = {}
    for nome, alvo, lado, sim in lugares:
        if d.where() and (d.where()[1], d.where()[2]) != alvo:
            goto(d, rom, alvo, CELULAS, (ESTACAO,), pasta, nome, fight_ok=True, matrix=MATRIZ,
                 avoid=[(48, 3), (32, 3), (39, 16), (22, 22), (24, 23), (26, 22), (23, 22), (24, 22), (25, 22)])
            advance(d, 4); d.wait(30)
        w = d.where()
        res[nome] = ler(lado, f"evento_{nome}", sim) and w is not None and (w[1], w[2]) == alvo
    # o terminal: a ultima caixa foi a da Chelsia (o registro e a fala); de volta a Horizon, a porta do ginasio
    goto(d, rom, (50, 4), CELULAS, (ESTACAO,), pasta, "volta", fight_ok=True, matrix=MATRIZ,
         avoid=[(48, 3), (32, 3), (39, 16), (22, 22)])
    walk(d, ["RIGHT"] * 2); d.wait(240); advance(d, 4)
    fora = d.where()
    v.foto(f"{pasta}/evento_fora.png")
    ok = all(res.values()) and fora is not None and fora[0] == HORIZON
    ok_total &= ok
    print(f"{'evento_do_lago':16} {res} fora {fora} {'ok' if ok else 'FALHOU'}")
    print("RESULTADO Horizon estacao:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
