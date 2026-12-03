#!/usr/bin/env python3
"""Teste dirigido de Voltara original (03/12, etapa 1), na ROM de conteudo + provas/visual + provas/porygon (warp pelo PC
do quarto).
Casos: Route 9 -> Voltara a pe pela borda leste da rota e a volta; as quatro portas (Centro e Mart de Viridian, as casas
de Saffron) e as saidas delas de volta para a frente da porta; a porta do ginasio fechada; os sete NPCs (Hoc, operario,
cientista, menina, recruta da Team Palm, guarda e velho); as quatro placas e as tres portas trancadas; os dois
gatilhos (o recruta barra a porta do Data Center antes do Hoc; a saida sul sem a 7a insignia).
Uso: qa_voltara.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance
import lunia_mundo as L

ROUTE9, VOLTARA = 18, 59                       # MAP_R10, MAP_T11
CENTRO, MART, CASA1, CASA2 = 501, 500, 399, 404  # MAP_T02PC0101, MAP_T02FS0101, MAP_T11R0501, MAP_T11R0801

CASOS = [
    # nome, mapa de inicio, (x, y) do GBA, passos, lado para ler ou None, condicao
    ("route9_para_voltara", "Route9", (45, 18), ["RIGHT"] * 5, None, ("mapa", VOLTARA)),
    ("voltara_para_route9", "Voltara", (2, 18), ["LEFT"] * 5, None, ("mapa", ROUTE9)),
    ("entra_no_centro", "Voltara", (9, 26), ["UP"], None, ("mapa", CENTRO)),
    ("entra_no_mart", "Voltara", (15, 26), ["UP"], None, ("mapa", MART)),
    ("entra_na_casa1", "Voltara", (16, 36), ["UP"], None, ("mapa", CASA1)),
    ("entra_na_casa2", "Voltara", (23, 36), ["UP"], None, ("mapa", CASA2)),
    ("sai_do_centro", "Voltara", (9, 26), ["UP", "ESPERA", "DOWN", "DOWN"], None, ("volta", (9, 26))),
    ("sai_do_mart", "Voltara", (15, 26), ["UP", "ESPERA", "DOWN", "DOWN"], None, ("volta", (15, 26))),
    ("sai_da_casa1", "Voltara", (16, 36), ["UP", "ESPERA", "DOWN", "DOWN"], None, ("volta", (16, 36))),
    ("sai_da_casa2", "Voltara", (23, 36), ["UP", "ESPERA", "DOWN", "DOWN"], None, ("volta", (23, 36))),
    ("ginasio_fechado", "Voltara", (41, 32), ["UP"], None, "gatilho"),  # etapa 3: a porta virou warp; o gatilho em (41,31) fala e devolve
    ("npc_hoc", "Voltara", (27, 19), [], "UP", "caixa"),
    ("npc_operario", "Voltara", (12, 21), [], "UP", "caixa"),
    ("npc_cientista", "Voltara", (40, 21), [], "UP", "caixa"),
    ("npc_menina", "Voltara", (20, 27), [], "UP", "caixa"),
    ("npc_recruta", "Voltara", (49, 18), [], "UP", "caixa"),
    ("npc_guarda", "Voltara", (32, 39), [], "DOWN", "caixa"),
    ("npc_velho", "Voltara", (50, 38), [], "UP", "caixa"),
    ("placa_cidade", "Voltara", (3, 18), [], "UP", "caixa"),
    ("placa_estacao", "Voltara", (31, 18), [], "UP", "caixa"),
    ("placa_data_center", "Voltara", (52, 18), [], "UP", "caixa"),
    ("placa_ginasio", "Voltara", (36, 31), [], "UP", "caixa"),
    ("porta_escritorio_a", "Voltara", (25, 7), [], "UP", "caixa"),
    ("porta_escritorio_b", "Voltara", (36, 7), [], "UP", "caixa"),
    ("porta_apartamentos", "Voltara", (4, 39), [], "UP", "caixa"),
    ("gatilho_data_center", "Voltara", (48, 18), ["UP"], None, "gatilho"),
    ("gatilho_saida_sul", "Voltara", (30, 40), ["DOWN"], None, "gatilho"),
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
        o = L.ORIGENS["Voltara"] if m == VOLTARA else L.ORIGENS["Route9"] if m == ROUTE9 else (0, 0)
        gw = (m, w[1] - o[0], w[2] - o[1]) if w else w
        if isinstance(cond, tuple) and cond[0] == "mapa":
            ok = m == cond[1]
        elif isinstance(cond, tuple) and cond[0] == "volta":
            ok = m == VOLTARA and gw[1:] == cond[1]
        elif cond == "gatilho":                                  # a fala e o passo para tras
            ok = caixa and m == VOLTARA and gw[1:] == (x, y)
        else:
            ok = caixa
        ok_total &= ok
        print(f"{nome:24} {gw} {'caixa' if caixa else ''} {'ok' if ok else 'FALHOU'}")
    print("RESULTADO Voltara:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
