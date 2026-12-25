#!/usr/bin/env python3
"""Teste dirigido da Route 4 original (30/11), na ROM de conteudo + provas/visual (warp pelo PC do quarto).

Casos: o portao leste de Ferralia (seta de warp -> casa de portao R31R0101 -> Route 4, com a insignia do Vessel desde 24/12: o
guarda barra quem nao tem, qa_route4_guarda.py) e a volta; os tres treinadores
pela visao (Yue, Qiao, Mara); as placas oeste e leste e a porta trancada do galpao; o comerciante; os tres itens.
Uso: qa_route4.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance
from qa_route3 import batalha
from qa_storm2 import Teste
import lunia_mundo as L

FERRALIA, ROUTE4, PORTAO = 76, 38, 97
INSIGNIA = struct.pack("<2H", 295, 2)                      # give_badge BADGE_PLAIN


def andar(d, passos):
    """Anda e resolve encontros (fala do treinador, batalha); devolve True se houve batalha."""
    houve = False
    for p in passos:
        antes = d.where()
        walk(d, [p])
        parado = d.where() == antes
        for _ in range(20 if parado else 13):
            if d.box_visible() or not d.top_is_field():
                houve |= batalha(d)
                break
            d.wait(15)
    return houve


CASOS = [
    # nome, mapa de inicio, (x, y) do GBA, passos, lado para ler ou None, condicao
    ("ferralia_para_o_portao", "Ferralia", (73, 25), ["RIGHT"] * 6, None, "portao"),
    ("portao_para_a_route4", "Ferralia", (73, 25), ["RIGHT"] * 6 + ["RIGHT"] * 12, None, "route4"),
    ("route4_volta_ao_portao", "Route4", (2, 16), ["LEFT"] * 4, None, "portao"),
    ("treinadora_yue", "Route4", (12, 17), ["RIGHT"] * 7, None, "batalha"),
    ("treinador_qiao", "Route4", (33, 16), ["RIGHT"] * 7, None, "batalha"),
    ("treinadora_mara", "Route4", (42, 13), ["RIGHT"] * 3, None, "batalha"),
    ("placa_oeste", "Route4", (13, 16), [], "UP", "caixa"),
    ("placa_leste", "Route4", (49, 16), [], "UP", "caixa"),
    ("porta_do_galpao", "Route4", (7, 16), [], "UP", "caixa"),
    ("comerciante", "Route4", (8, 17), [], "DOWN", "caixa"),
    ("item_super_potion", "Route4", (19, 13), [], "UP", "caixa"),
    ("item_oran_berry", "Route4", (17, 21), [], "DOWN", "caixa"),
    ("item_oran_berry_2", "Route4", (16, 23), [], "RIGHT", "caixa"),
]


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    d = v.d
    s = Teste(v, pasta, rom)
    ok_total = True
    for nome, mapa, (x, y), passos, ler, cond in CASOS:
        if nome == "portao_para_a_route4":                 # so passa com a insignia do Vessel
            s.ir(FERRALIA, *L.gba(mapa, x, y), cod=INSIGNIA)
        else:
            v.ir(*L.gba(mapa, x, y), espera=40)
        advance(d, 3); d.wait(20)
        houve = andar(d, passos)
        d.wait(90)
        caixa = False
        if ler:
            d.press(ler, 4, 20); d.press("A", 4, 60); d.wait(120)
            caixa = d.box_visible()
        v.foto(f"{pasta}/{nome}.png")
        advance(d, 10); d.wait(40)
        w = d.where()
        m = w[0] if w else None
        if cond == "portao":
            ok = m == PORTAO
        elif cond == "route4":
            ok = m == ROUTE4
        elif cond == "batalha":
            ok = houve and m == ROUTE4
        else:
            ok = caixa
        ok_total &= ok
        gw = (m, w[1] - L.ORIGENS["Route4"][0], w[2] - L.ORIGENS["Route4"][1]) if w and m == ROUTE4 else w
        print(f"{nome:26} {gw} {'batalha' if houve else ''} {'caixa' if caixa else ''} {'ok' if ok else 'FALHOU'}")
    print("RESULTADO Route 4:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
