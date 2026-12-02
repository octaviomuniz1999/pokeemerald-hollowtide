#!/usr/bin/env python3
"""Teste dirigido do ginasio de Horizon (01/12, etapa 2), na ROM de conteudo + provas/visual + provas/porygon (warp
pelo PC do quarto direto para o interior, mapa 473 = MAP_T03GYM0101).

Casos (cada um com warp novo): a saida leva a Horizon, na frente do ginasio; a estatua e o guia falam; cada um dos tres
treinadores luta pela visao (um passo para dentro da linha dele).
Depois, numa sessao so: a Chelsia fala, luta e da a insignia; falando de novo, a fala de depois; a estatua muda.
Uso: qa_horizon_ginasio.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance
from qa_route3 import batalha
import lunia_mundo as L

GINASIO, HORIZON, CASA = 473, 55, 63
CASOS = [
    # nome, (x, y) no interior, passos, lado para ler ou None, condicao
    ("saida", (7, 26), ["DOWN"] * 2, None, "horizon"),
    ("estatua", (4, 26), [], "UP", "caixa"),
    ("guia", (11, 26), [], "UP", "caixa"),
    ("treinador_a", (8, 22), ["UP"] * 2, None, "batalha"),
    ("treinador_b", (7, 16), ["UP"] * 2, None, "batalha"),
    ("treinador_c", (7, 12), ["UP"] * 2, None, "batalha"),
]


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    d = v.d
    ok_total = True
    ox, oy = L.ORIGENS["Horizon"]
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
            # a porta fica atras do gatilho do ginasio fechado (sem o lago, ele devolve o jogador um passo)
            ok = m == HORIZON and w[1] - ox == 39 and w[2] - oy in (29, 30, 31)
        elif cond == "batalha":
            ok = houve
        else:
            ok = caixa
        ok_total &= ok
        print(f"{nome:16} {w} {'caixa' if caixa else ''}{'batalha' if houve else ''} {'ok' if ok else 'FALHOU'}")
    # a Chelsia, numa sessao so. 02/12: o time do save de teste e fraco e o resultado da luta muda com o estado do
    # emulador (que muda a cada ROM nova); se o jogador desmaiar (volta para casa, mapa 63), a luta e repetida (ate 3x)
    fala = luta = insignia = False
    for tentativa in range(3):
        v.ir(7, 5, espera=40 + 97 * tentativa, mapa=GINASIO); advance(d, 3)  # v.ir volta ao mesmo estado: esperar
        d.press("UP", 4, 20); d.press("A", 4, 60); d.wait(120)              # outro tanto muda o sorteio da luta
        fala = d.box_visible()
        v.foto(f"{pasta}/chelsia_1_fala.png")
        luta = insignia = False
        for _ in range(40):
            d.press("A", 4, 40)
            if not d.top_is_field():
                luta = True
                break
        for _ in range(1500):                                        # a batalha ate a volta ao campo
            if d.top_is_field():
                break
            d.press("A", 4, 20)
        for _ in range(80):                                          # a 1a caixa depois e a da insignia (foto)
            d.wait(15)
            if d.top_is_field() and d.box_visible():
                d.wait(60); v.foto(f"{pasta}/chelsia_2_insignia.png")
                insignia = True
                break
        w = d.where()
        if not (luta and w is not None and w[0] == CASA):
            break
        print(f"{'chelsia':16} tentativa {tentativa + 1}: o time do save de teste perdeu (volta para casa); de novo")
        insignia = False
        advance(d, 10); d.wait(60)
    for i in range(60):                                  # a insignia, a TM127 Dazzling Gleam (02/12) e a fala da TM
        if not d.box_visible():
            d.wait(60)
            if not d.box_visible():
                break
        v.foto(f"{pasta}/chelsia_2_caixa_{i:02d}.png")
        d.press("A", 4, 50)
    d.wait(120)
    d.press("UP", 4, 20); d.press("A", 4, 60); d.wait(150)
    depois = d.box_visible()
    v.foto(f"{pasta}/chelsia_3_depois.png")
    advance(d, 8, key="A"); d.wait(60)
    w = d.where()
    ok = fala and luta and insignia and depois and w is not None and w[0] == GINASIO
    ok_total &= ok
    print(f"{'chelsia':16} fala {fala} luta {luta} insignia {insignia} depois {depois} {w} {'ok' if ok else 'FALHOU'}")
    print("RESULTADO Horizon ginasio:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
