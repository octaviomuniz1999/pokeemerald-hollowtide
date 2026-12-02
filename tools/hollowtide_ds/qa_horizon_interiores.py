#!/usr/bin/env python3
"""Teste dirigido dos interiores de Horizon (02/12, etapa 3), na ROM de conteudo + provas/visual + provas/porygon (warp
pelo PC do quarto direto para cada interior).

Casos (cada um com warp novo, como em qa_tradepost_interiores): no Star Pavilion (Celadon Mansion 1F, mapa 376) os cinco
NPCs e quatro exposicoes; no Centro (393), no Mart (478) e nas casas 1 (382), 3 (481) e 4 (483) os NPCs do GBA.
Depois: a saida do Star Pavilion leva a Horizon, na frente dele; o pescador da casa 3 da a SUPER ROD uma vez so (na
segunda conversa, a fala de quem ja tem a vara).
Uso: qa_horizon_interiores.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance
import lunia_mundo as L

PAVILHAO, CENTRO, MART, CASA1, CASA3, CASA4, HORIZON = 376, 393, 478, 382, 481, 483, 55
CASOS = [
    # nome, mapa, x, z (onde o jogador fica), lado para falar
    ("pavilhao_atendente", PAVILHAO, 14, 11, "UP"),
    ("pavilhao_guia", PAVILHAO, 6, 12, "LEFT"),
    ("pavilhao_astronomo", PAVILHAO, 5, 4, "RIGHT"),    # (6,5) e onde o jogador esta no quarto: o warp parecia ja feito
    ("pavilhao_garoto", PAVILHAO, 12, 5, "UP"),
    ("pavilhao_visitante", PAVILHAO, 3, 9, "UP"),
    ("pavilhao_lanterna", PAVILHAO, 2, 3, "UP"),
    ("pavilhao_espelho", PAVILHAO, 12, 3, "UP"),
    ("pavilhao_luneta", PAVILHAO, 8, 7, "RIGHT"),
    ("pavilhao_moon_stone", PAVILHAO, 8, 9, "RIGHT"),
    ("centro_mulher", CENTRO, 5, 18, "UP"),
    ("centro_menina", CENTRO, 12, 16, "UP"),
    ("mart_mulher", MART, 8, 7, "UP"),
    ("mart_rapaz", MART, 7, 10, "UP"),
    ("mart_marinheiro", MART, 11, 10, "UP"),
    ("casa1_homem", CASA1, 1, 5, "UP"),
    ("casa1_mulher", CASA1, 6, 7, "UP"),
    ("casa4_mulher", CASA4, 5, 6, "UP"),
    ("casa4_garoto", CASA4, 2, 6, "UP"),
]


def falas(v, pasta):
    """Os casos de fala, como em qa_tradepost_interiores (tentativas dos lados da casa do NPC), na mesma Visita (um
    segundo emulador no mesmo processo derruba o py-desmume)."""
    d = v.d
    ok_total = True
    for nome, mapa, x, z, lado in CASOS:
        dx, dz = {"UP": (0, -1), "DOWN": (0, 1), "LEFT": (-1, 0), "RIGHT": (1, 0)}[lado]
        nx, nz = x + dx, z + dz
        lados = [(x, z, lado), (nx - 1, nz, "RIGHT"), (nx + 1, nz, "LEFT"), (nx, nz - 1, "DOWN")] * 3
        caixa, w = False, None
        for tentativa in range(12):
            px, pz, pl = lados[tentativa]
            w = v.ir(px, pz, espera=40, mapa=mapa)
            advance(d, 3); d.wait(20 + 90 * (tentativa // 4))
            d.press(pl, 4, 20); d.press("A", 4, 60); d.wait(50)
            caixa = d.box_visible()
            if caixa:
                d.wait(150)
                break
            d.wait(90)
        v.foto(f"{pasta}/{nome}.png")
        advance(d, 10); d.wait(30)
        ok = w is not None and w[0] == mapa and caixa
        ok_total &= ok
        print(f"{nome:28} {w} {'caixa' if caixa else 'SEM caixa'} {'ok' if ok else 'FALHOU'}")
    return ok_total


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    d = v.d
    ok_total = falas(v, pasta)
    ox, oy = L.ORIGENS["Horizon"]
    # saida do Star Pavilion: a porta (47,9); o gatilho de fechado (sem o lago) devolve o jogador um passo
    v.ir(7, 12, espera=40, mapa=PAVILHAO); advance(d, 3)
    walk(d, ["DOWN"] * 2); d.wait(200); advance(d, 8); d.wait(60)
    w = d.where()
    v.foto(f"{pasta}/pavilhao_saida.png")
    ok = w is not None and w[0] == HORIZON and w[1] - ox in (46, 47) and 9 <= w[2] - oy <= 12
    ok_total &= ok
    print(f"{'pavilhao_saida':28} {w} {'ok' if ok else 'FALHOU'}")

    # o pescador da casa 3: Sim -> a SUPER ROD; de novo -> a fala de quem ja tem
    def falar(nome, apertos):
        d.press("UP", 4, 20); d.press("A", 4, 60); d.wait(120)
        c = d.box_visible()
        v.foto(f"{pasta}/{nome}.png")
        for _ in range(apertos):
            d.press("A", 4, 50)
        for _ in range(40):
            if not d.box_visible():
                d.wait(60)
                if not d.box_visible():
                    break
            d.press("A", 4, 50)
        d.wait(60)
        return c
    v.ir(5, 6, espera=40, mapa=CASA3); advance(d, 3)
    oferta = falar("casa3_pescador_oferta", 8)
    d.press("UP", 4, 20); d.press("A", 4, 60); d.wait(150)
    de_novo = d.box_visible()
    v.foto(f"{pasta}/casa3_pescador_depois.png")
    advance(d, 6); d.wait(40)
    w = d.where()
    ok = oferta and de_novo and w is not None and w[0] == CASA3
    ok_total &= ok
    print(f"{'casa3_pescador':28} oferta {oferta} depois {de_novo} {w} {'ok' if ok else 'FALHOU'}")
    print("RESULTADO Horizon interiores:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
