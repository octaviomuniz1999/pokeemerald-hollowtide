#!/usr/bin/env python3
"""Teste dirigido do ginasio de Pillarton (01/12, etapa 2), na ROM de conteudo + provas/visual (warp pelo PC do quarto
direto para o interior, mapa 365 = MAP_T06GYM0101).

Casos (cada um com warp novo): a saida leva a Pillarton, na frente da porta; as estatuas e o guia falam; cada um dos
seis treinadores luta pela visao (um passo para dentro da linha dele); a barreira eletrica de Vermilion nao esta mais
no corredor (o jogador anda ate o Tchum).
Depois, numa sessao so: o Tchum fala, luta e da a insignia; falando de novo, a fala de depois.
A ROM precisa da prova provas/porygon tambem: ela liga FLAG_GOT_TRAINER_CARD (a cena da mae, que o QA pula), que
esconde a barreira eletrica de Vermilion.
Uso: qa_pillarton_ginasio.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance, goto
from qa_route3 import batalha
import lunia_mundo as L

GINASIO, PILLARTON, MATRIZ = 365, 19, 255    # MATRIZ: a matriz do mapa 365 (um bloco, 313)
CASOS = [
    # nome, (x, y) no interior, passos, lado para ler ou None, condicao
    ("saida", (6, 21), ["DOWN"] * 2, None, "pillarton"),
    ("estatua", (8, 21), [], "UP", "caixa"),             # a da esquerda (4, 21) fica na visao do Humberto
    ("guia", (9, 21), [], "UP", "caixa"),
    ("humberto", (6, 21), ["LEFT"], None, "batalha"),
    ("ashley", (10, 21), ["UP"] * 2, None, "batalha"),
    ("jared", (6, 14), ["LEFT"], None, "batalha"),
    ("darius", (7, 16), ["LEFT"], None, "batalha"),
    ("flint", (7, 14), ["RIGHT"], None, "batalha"),
    ("edwardo", (6, 11), ["UP"] * 2, None, "batalha"),
    ("corredor_livre", (5, 11), ["UP"] * 6, None, "corredor"),
]


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    d = v.d
    ok_total = True
    for nome, (x, y), passos, ler, cond in CASOS:
        v.ir(x, y, espera=40, mapa=GINASIO)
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
        d.wait(90)
        caixa = False
        if ler:
            d.press(ler, 4, 20); d.press("A", 4, 60); d.wait(150)
            caixa = d.box_visible()
        v.foto(f"{pasta}/{nome}.png")
        advance(d, 10); d.wait(40)
        w = d.where()
        m = w[0] if w else None
        if cond == "pillarton":
            ok = m == PILLARTON and (w[1] - L.ORIGENS["Pillarton"][0], w[2] - L.ORIGENS["Pillarton"][1]) == (43, 19)
        elif cond == "batalha":
            ok = houve
        elif cond == "corredor":
            ok = m == GINASIO and w[2] == 5                 # passou pelas linhas 8 e 10 (a barreira de Vermilion)
        else:
            ok = caixa
        ok_total &= ok
        print(f"{nome:16} {w} {'caixa' if caixa else ''}{'batalha' if houve else ''} {'ok' if ok else 'FALHOU'}")
    # o Tchum, numa sessao so
    v.ir(6, 5, espera=40, mapa=GINASIO); advance(d, 3)
    d.press("UP", 4, 20); d.press("A", 4, 60); d.wait(120)
    fala = d.box_visible()
    v.foto(f"{pasta}/tchum_1_fala.png")
    luta = insignia = False
    for _ in range(40):
        d.press("A", 4, 40)
        if not d.top_is_field():
            luta = True
            break
    # a batalha ate a volta ao campo; depois, a 1a caixa e a da insignia (foto) e o resto e passado com A
    for _ in range(1500):
        if d.top_is_field():
            break
        d.press("A", 4, 20)
    for _ in range(80):
        d.wait(15)
        if d.top_is_field() and d.box_visible():
            d.wait(60); v.foto(f"{pasta}/tchum_2_insignia.png")
            insignia = True
            break
    for i in range(16):                                         # insignia, TM106 Bulldoze (02/12) e a fala da TM
        d.press("A", 4, 40); d.wait(20)
        if d.box_visible():
            v.foto(f"{pasta}/tchum_2_caixa_{i:02d}.png")
    d.wait(120)
    d.press("UP", 4, 20); d.press("A", 4, 60); d.wait(150)
    depois = d.box_visible()
    v.foto(f"{pasta}/tchum_3_depois.png")
    advance(d, 8, key="A"); d.wait(60)
    w = d.where()
    ok = fala and luta and insignia and depois and w is not None and w[0] == GINASIO
    ok_total &= ok
    print(f"{'tchum':16} fala {fala} luta {luta} insignia {insignia} depois {depois} {w} {'ok' if ok else 'FALHOU'}")
    # reentrada, numa sessao so: a barreira aberta na 1a entrada (flags) continua aberta depois de sair e voltar
    v.ir(6, 21, espera=40, mapa=GINASIO); advance(d, 3)
    walk(d, ["DOWN"] * 2); d.wait(200)
    fora = d.where()
    walk(d, ["UP"] * 2); d.wait(200)
    dentro = d.where()
    goto(d, rom, (5, 11), [(0, 0)], (GINASIO,), pasta, "reentrada", fight_ok=True, matrix=MATRIZ,
         avoid=[(5, 13), (3, 16), (10, 14), (2, 21), (11, 19), (8, 9), (9, 20)])
    walk(d, ["UP"] * 6); d.wait(60)
    w = d.where()
    v.foto(f"{pasta}/reentrada_corredor.png")
    ok = (fora is not None and fora[0] == PILLARTON and dentro is not None and dentro[0] == GINASIO
          and w is not None and (w[0], w[2]) == (GINASIO, 5))
    ok_total &= ok
    print(f"{'reentrada':16} fora {fora} dentro {dentro} corredor {w} {'ok' if ok else 'FALHOU'}")
    print("RESULTADO Pillarton ginasio:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
