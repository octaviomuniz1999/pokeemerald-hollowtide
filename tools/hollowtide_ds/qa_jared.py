#!/usr/bin/env python3
"""Jared, o montanhista do ginasio de Pillarton (vaga 460), de volta ao time dele (23/12): Geodude 26 e Diglett 26.
O GBA tinha passado a vaga para o Otto da Route 14 (Rockruff 42, Houndoom 44). ROM de conteudo + provas/visual (+ porygon).
Warp para o interior do ginasio (mapa 365), um passo para dentro da visao do Jared: ele ve o jogador, fala e luta. Na
batalha, o time do adversario e lido na memoria (especie e nivel); capturas da fala de desafio, da batalha e da fala
de depois (o nome sai na tela "Hiker Jared would like to battle!").
Uso: qa_jared.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, shutil, struct, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance

GINASIO = 365
GEODUDE, DIGLETT, ROCKRUFF, HOUNDOOM = 74, 50, 744, 229
RAM0 = 0x02000000


def mons(r, especies):
    """(especie, nivel) dos Pokemon de batalha na RAM (mesma busca do qa_encontros: golpes, HP e nivel coerentes)."""
    achados = set()
    for sp in especies:
        i = r.find(struct.pack("<H", sp))
        while i >= 0:
            if i + 0x70 < len(r) and 1 <= r[i + 0x34] <= 100:
                hp, mx = struct.unpack_from("<iI", r, i + 0x4C)
                mv = struct.unpack_from("<4H", r, i + 0x0C)
                if 0 < mx < 1000 and 0 <= hp <= mx and all(m < 1000 for m in mv) and mv[0]:
                    achados.add((sp, r[i + 0x34]))
            i = r.find(struct.pack("<H", sp), i + 1)
    return achados


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    d = v.d
    v.ir(6, 14, espera=40, mapa=GINASIO)
    advance(d, 3); d.wait(20)
    walk(d, ["LEFT"])
    fala = luta = False
    vistos, n = set(), 0
    for it in range(900):
        if not d.top_is_field():
            if not luta:
                d.wait(240); v.foto(f"{pasta}/jared_2_batalha.png")
            luta = True
            if it % 5 == 0:
                vistos |= mons(bytes(d.emu.memory.unsigned[RAM0:RAM0 + 0x400000]), (GEODUDE, DIGLETT, ROCKRUFF, HOUNDOOM))
        elif d.box_visible():
            if not fala:
                d.wait(60); v.foto(f"{pasta}/jared_1_desafio.png")
            fala = True
        elif luta:
            n += 1
            if n > 8:
                break
        d.press("A", 4, 20)
    d.wait(60)
    w = d.where()
    depois = False
    for lado in ("LEFT", "UP", "DOWN", "RIGHT"):               # o Jared veio ate o jogador: o lado dele nao e fixo
        d.press(lado, 3, 20); d.press("A", 4, 60); d.wait(120)
        if d.box_visible():
            depois = True
            break
    v.foto(f"{pasta}/jared_3_depois.png")
    advance(d, 6)
    # a busca por especie acha muitos u16 iguais por acaso: valem os niveis exatos dos dois times
    jared = {(GEODUDE, 26), (DIGLETT, 26)} <= vistos
    otto = vistos & {(ROCKRUFF, 42), (HOUNDOOM, 44)}
    ok = fala and luta and depois and jared and not otto
    print(f"jared: desafio {fala}, luta {luta}, Geodude 26 e Diglett 26 na memoria da batalha {jared}, time do Otto "
          f"(Rockruff 42 / Houndoom 44) {sorted(otto) or 'ausente'}, fala depois {depois}, {w}")
    print(f"RESULTADO qa_jared: {'ok' if ok else 'FALHOU'}")
    return ok


if __name__ == "__main__":
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
