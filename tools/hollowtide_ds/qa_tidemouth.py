#!/usr/bin/env python3
"""Teste dirigido de Tidemouth original (08/12, etapa 1), na ROM de conteudo + provas/visual + provas/porygon (warp pelo
PC do quarto).
Casos: Route 10 -> Tidemouth a pe pela estrada do norte e a volta; as cinco portas abertas (Centro de Cinnabar, Mart de
Pewter, motel na casa 2 de Pewter, casas 2 e 4 nas casas de Viridian e de Lavender) e as saidas delas de volta para a
frente da porta; os tres gatilhos (porto, ginasio pelas duas colunas da escada e hotel: falam e devolvem o jogador); os
oito NPCs (Nami duas vezes: primeira conversa e de novo); as cinco placas e a placa sul da Route 10 (celula de
Tidemouth).
Uso: qa_tidemouth.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance
import lunia_mundo as L

ROUTE10, TIDEMOUTH = 91, 57                    # MAP_W19, MAP_T09
CENTRO, MART, MOTEL, CASA2, CASA4 = 508, 474, 472, 497, 438   # T09PC0101, T03FS0101, T03R0201, T02R0201, T05R0601

CASOS = [
    # nome, mapa de inicio, (x, y) do GBA, passos, lado para ler ou None, condicao. A divisa de header fica na linha 128
    # do desenho (celulas da linha 4 sao de Tidemouth): linha 52 da Route 10, 8 linhas acima de Tidemouth; a Luana
    # (linha 48 da Route 10) ve so a propria linha
    ("route10_para_tidemouth", "Route10", (18, 49), ["DOWN"] * 6, None, ("mapa", TIDEMOUTH)),
    ("tidemouth_para_route10", "Tidemouth", (30, 4), ["UP"] * 14, None, ("mapa", ROUTE10)),
    ("entra_no_centro", "Tidemouth", (21, 15), ["UP"], None, ("mapa", CENTRO)),
    ("entra_no_mart", "Tidemouth", (27, 15), ["UP"], None, ("mapa", MART)),
    ("entra_no_motel", "Tidemouth", (7, 14), ["UP"], None, ("mapa", MOTEL)),
    ("entra_na_casa2", "Tidemouth", (5, 28), ["UP"], None, ("mapa", CASA2)),
    ("entra_na_casa4", "Tidemouth", (45, 26), ["UP"], None, ("mapa", CASA4)),
    ("sai_do_centro", "Tidemouth", (21, 15), ["UP", "ESPERA", "DOWN", "DOWN"], None, ("volta", (21, 15))),
    ("sai_do_mart", "Tidemouth", (27, 15), ["UP", "ESPERA", "DOWN", "DOWN"], None, ("volta", (27, 15))),
    ("sai_do_motel", "Tidemouth", (7, 14), ["UP", "ESPERA", "DOWN", "DOWN"], None, ("volta", (7, 14))),
    ("sai_da_casa2", "Tidemouth", (5, 28), ["UP", "ESPERA", "DOWN", "DOWN"], None, ("volta", (5, 28))),
    ("sai_da_casa4", "Tidemouth", (45, 26), ["UP", "ESPERA", "DOWN", "DOWN"], None, ("volta", (45, 26))),
    ("gatilho_porto", "Tidemouth", (33, 38), ["UP"], None, "gatilho"),
    ("gatilho_ginasio_esq", "Tidemouth", (18, 26), ["UP"], None, "gatilho"),
    ("gatilho_ginasio_dir", "Tidemouth", (19, 26), ["UP"], None, "gatilho"),
    ("gatilho_hotel", "Tidemouth", (44, 18), ["UP"], None, "gatilho"),
    ("npc_nami", "Tidemouth", (31, 19), [], "UP", "caixa"),
    ("npc_nami_de_novo", "Tidemouth", (31, 19), [], "UP", "caixa"),
    ("npc_marinheiro", "Tidemouth", (24, 20), [], "UP", "caixa"),
    ("npc_turista", "Tidemouth", (10, 19), [], "UP", "caixa"),
    ("npc_recepcionista", "Tidemouth", (46, 19), [], "UP", "caixa"),
    ("npc_marinheiro_porto", "Tidemouth", (34, 38), [], "RIGHT", "caixa"),
    ("npc_homem_ginasio", "Tidemouth", (16, 29), [], "UP", "caixa"),
    ("npc_garoto", "Tidemouth", (50, 39), [], "UP", "caixa"),
    ("npc_senhora", "Tidemouth", (8, 30), [], "UP", "caixa"),
    ("placa_cidade", "Tidemouth", (29, 9), [], "UP", "caixa"),
    ("placa_hotel", "Tidemouth", (39, 15), [], "UP", "caixa"),
    ("placa_porto", "Tidemouth", (29, 38), [], "UP", "caixa"),
    ("placa_ginasio", "Tidemouth", (13, 28), [], "UP", "caixa"),
    ("placa_terminal", "Tidemouth", (33, 37), [], "UP", "caixa"),
    ("placa_sul_route10", "Route10", (21, 55), [], "UP", "caixa"),
]


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    d = v.d
    ok_total = True
    for nome, mapa, (x, y), passos, ler, cond in CASOS:
        v.ir(*L.gba(mapa, x, y), espera=40)
        advance(d, 3); d.wait(20)
        for p in passos:
            if p == "ESPERA":                                     # o fade do warp
                d.wait(180); continue
            walk(d, [p])
        d.wait(60)
        caixa = False
        if ler:
            d.press(ler, 4, 20); d.press("A", 4, 60); d.wait(120)
            caixa = d.box_visible()
        elif cond == "gatilho":
            for _ in range(20):
                if d.box_visible():
                    caixa = True; break
                d.wait(10)
        v.foto(f"{pasta}/{nome}.png")
        advance(d, 12); d.wait(60)
        w = d.where()
        m = w[0] if w else None
        o = L.ORIGENS["Tidemouth"] if m == TIDEMOUTH else L.ORIGENS["Route10"] if m == ROUTE10 else (0, 0)
        gw = (m, w[1] - o[0], w[2] - o[1]) if w else w
        if isinstance(cond, tuple) and cond[0] == "mapa":
            ok = m == cond[1]
        elif isinstance(cond, tuple) and cond[0] == "volta":
            ok = m == TIDEMOUTH and gw[1:] == cond[1]
        elif cond == "gatilho":                                  # a fala e o passo para tras
            ok = caixa and m == TIDEMOUTH and gw[1:] == (x, y)
        else:
            ok = caixa
        ok_total &= ok
        print(f"{nome:24} {gw} {'caixa' if caixa else ''} {'ok' if ok else 'FALHOU'}")
    print("RESULTADO Tidemouth:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
