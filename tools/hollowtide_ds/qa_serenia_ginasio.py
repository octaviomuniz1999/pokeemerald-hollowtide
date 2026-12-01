#!/usr/bin/env python3
"""Teste dirigido do ginasio de Serenia (01/12, etapa 2), na ROM de conteudo + provas/visual + provas/porygon (warp
pelo PC do quarto direto para o interior, mapa 427 = MAP_T04GYM0101).

Casos (cada um com warp novo): a saida leva a Serenia, na frente da porta; o guia fala; cada um dos tres treinadores
luta pela visao (subindo o corredor da direita).
Depois, numa sessao so: a Jade fala, luta e da a insignia e a TM; falando de novo, a fala de depois.
Uso: qa_serenia_ginasio.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance, goto
from qa_route3 import batalha
import lunia_mundo as L

GINASIO, SERENIA, MATRIZ = 427, 52, 257    # MATRIZ: a matriz do mapa 427 (um bloco, 315)
CASOS = [
    # nome, (x, y) no interior, passos, lado para ler ou None, condicao
    ("saida", (10, 24), ["DOWN"] * 2, None, "serenia"),
    ("guia", (13, 22), [], "UP", "caixa"),
    ("treinador_a", (19, 20), ["UP"] * 2, None, "batalha"),
    ("treinadora_b", (19, 14), ["UP"] * 2, None, "batalha"),
    ("treinador_c", (19, 10), ["UP"] * 2, None, "batalha"),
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
        if cond == "serenia":
            ok = m == SERENIA and (w[1] - L.ORIGENS["Serenia"][0], w[2] - L.ORIGENS["Serenia"][1]) == (33, 19)
        elif cond == "batalha":
            ok = houve
        else:
            ok = caixa
        ok_total &= ok
        print(f"{nome:16} {w} {'caixa' if caixa else ''}{'batalha' if houve else ''} {'ok' if ok else 'FALHOU'}")
    # a Jade, numa sessao so
    v.ir(10, 2, espera=40, mapa=GINASIO); advance(d, 3)
    d.press("UP", 4, 20); d.press("A", 4, 60); d.wait(120)
    fala = d.box_visible()
    v.foto(f"{pasta}/jade_1_fala.png")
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
            d.wait(60); v.foto(f"{pasta}/jade_2_insignia.png")
            insignia = True
            break
    advance(d, 16, key="A"); d.wait(120)
    d.press("UP", 4, 20); d.press("A", 4, 60); d.wait(150)
    depois = d.box_visible()
    v.foto(f"{pasta}/jade_3_depois.png")
    advance(d, 8, key="A"); d.wait(60)
    w = d.where()
    ok = fala and luta and insignia and depois and w is not None and w[0] == GINASIO
    ok_total &= ok
    print(f"{'jade':16} fala {fala} luta {luta} insignia {insignia} depois {depois} {w} {'ok' if ok else 'FALHOU'}")
    print("RESULTADO Serenia ginasio:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
