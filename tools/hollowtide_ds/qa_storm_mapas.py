#!/usr/bin/env python3
"""Teste dirigido da Storm Ridge, do Storm Summit e dos interiores (17/12, Cap. 12 etapa 1b), na ROM de conteudo +
provas/visual + provas/porygon (warp pelo PC do quarto; a ligacao com a Passway e testada no qa_storm.py).
90 = MAP_T31 (o cume e a crista ate a linha 38), 32 = MAP_R28 (a trilha e as 7 ultimas linhas da crista), 296 = MAP_R26R0101
(a cabana da Joy), 462 = MAP_D41R0105 (a caverna do Steven), 526 = MAP_D52R0103 (o epilogo).

Casos (coordenadas do GBA): as divisas trilha <-> crista (deslocamento 0) e crista <-> cume (deslocamento 6), pela
escada longa e pelo alto da crista fora dela; as tres escadas da crista e a do cume; os paredoes nao deixam passar
(subindo e descendo fora da escada, as muretas da escada longa, o paredao do cume); as bordas (o enchimento segura,
tambem no norte do cume, onde antes vinha o mar de Breezeport); as pedras soltas; os 2 itens e a placa da crista; a porta
da cabana (entra e sai); a boca da caverna (entra e sai); o montanhista e os 3 itens da caverna; o epilogo (warp da
prova para dentro, e a porta do corredor volta para a boca da caverna).
Uso: qa_storm_mapas.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita, TAM
from qa_cap1 import walk, advance
from qa_route7 import andar
from qa_liga import placa_visivel
import lunia_mundo as L

T31, R28, CABANA, CAVERNA, EPILOGO = 90, 32, 296, 462, 526
MAPAS = ("StormSummit", "StormRidge", "StormTrail")
CASOS = [
    # nome, mapa de inicio, (x, y) do GBA, passos, lado para ler ou None, condicao (mapa, x, y) ou "caixa"
    ("divisa_trilha_para_crista", "StormTrail", (8, 2), ["UP"] * 4, None, ("StormRidge", 8, 44)),
    ("divisa_crista_para_trilha", "StormRidge", (9, 44), ["DOWN"] * 4, None, ("StormTrail", 9, 2)),
    ("escada_de_baixo_da_crista", "StormRidge", (18, 34), ["UP"] * 4, None, ("StormRidge", 18, 30)),
    ("escada_do_meio_da_crista", "StormRidge", (17, 22), ["UP"] * 4, None, ("StormRidge", 17, 18)),
    ("escada_longa_ate_o_cume", "StormRidge", (17, 13), ["UP"] * 15, None, ("StormSummit", 11, 20)),
    ("divisa_cume_para_crista", "StormSummit", (12, 19), ["DOWN"] * 4, None, ("StormRidge", 18, 1)),
    ("divisa_cume_alto_oeste", "StormSummit", (3, 20), ["DOWN"] * 3, None, ("StormRidge", 9, 1)),
    ("divisa_alto_leste_cume", "StormRidge", (25, 1), ["UP"] * 3, None, ("StormSummit", 19, 20)),
    ("escada_do_cume", "StormSummit", (11, 16), ["UP"] * 6, None, ("StormSummit", 11, 10)),
    ("paredao_de_baixo_subindo", "StormRidge", (10, 33), ["UP"] * 3, None, ("StormRidge", 10, 33)),
    ("paredao_de_baixo_descendo", "StormRidge", (10, 30), ["DOWN"] * 3, None, ("StormRidge", 10, 31)),
    ("paredao_do_meio_subindo", "StormRidge", (25, 21), ["UP"] * 3, None, ("StormRidge", 25, 21)),
    ("paredao_de_cima_subindo", "StormRidge", (25, 13), ["UP"] * 3, None, ("StormRidge", 25, 13)),
    ("paredao_de_cima_descendo", "StormRidge", (28, 10), ["DOWN"] * 3, None, ("StormRidge", 28, 11)),
    ("alto_sem_mureta_oeste", "StormRidge", (17, 5), ["LEFT"] * 3, None, ("StormRidge", 14, 5)),
    ("alto_sem_mureta_leste", "StormRidge", (18, 5), ["RIGHT"] * 3, None, ("StormRidge", 21, 5)),
    ("alto_para_a_escada", "StormRidge", (15, 5), ["RIGHT"] * 3, None, ("StormRidge", 18, 5)),
    ("paredao_do_cume_subindo", "StormSummit", (15, 14), ["UP"] * 3, None, ("StormSummit", 15, 14)),
    ("paredao_do_cume_descendo", "StormSummit", (15, 11), ["DOWN"] * 3, None, ("StormSummit", 15, 12)),
    ("borda_oeste_crista", "StormRidge", (1, 13), ["LEFT"] * 4, None, ("StormRidge", 0, 13)),
    ("borda_leste_crista", "StormRidge", (34, 21), ["RIGHT"] * 4, None, ("StormRidge", 35, 21)),
    ("borda_norte_cume", "StormSummit", (13, 6), ["UP"] * 4, None, ("StormSummit", 13, 4)),
    ("borda_norte_cume_lado", "StormSummit", (2, 6), ["UP"] * 5, None, ("StormSummit", 2, 3)),
    ("morrinho_da_caverna", "StormSummit", (7, 9), ["DOWN"] * 3, None, ("StormSummit", 7, 9)),
    ("borda_oeste_cume", "StormSummit", (1, 18), ["LEFT"] * 4, None, ("StormSummit", 0, 18)),
    ("borda_leste_cume", "StormSummit", (22, 14), ["RIGHT"] * 4, None, ("StormSummit", 23, 14)),
    ("pedra_solta_crista", "StormRidge", (21, 34), ["UP"] * 2, None, ("StormRidge", 21, 34)),
    ("pedra_solta_cume", "StormSummit", (5, 6), ["UP"] * 2, None, ("StormSummit", 5, 6)),
    ("item_pp_max", "StormRidge", (26, 43), [], "UP", "caixa"),
    ("item_full_restore", "StormRidge", (10, 17), [], "UP", "caixa"),
    ("placa_da_cabana", "StormRidge", (16, 38), [], "UP", "caixa"),
]
CAVERNA_CASOS = [   # nome, (x, z) do interior, lado para falar
    ("montanhista", (11, 21), "UP"),
    ("item_salamencite", (18, 3), "UP"),
    ("item_garchompite", (2, 13), "UP"),
    ("item_full_restore_caverna", (18, 12), "UP"),
]


def rel(w):
    """(mapa do GBA, x, y) para os tiles da montanha; o resto como veio."""
    if w and w[0] in (T31, R28):
        for m in MAPAS:
            o, (tw, th) = L.ORIGENS[m], TAM[m]
            if o[0] <= w[1] < o[0] + tw and o[1] <= w[2] < o[1] + th:
                return (m, w[1] - o[0], w[2] - o[1])
    return w


def caso(v, nome, mapa, xy, passos, ler, cond, pasta):
    d = v.d
    v.ir(*L.gba(mapa, *xy), espera=40)
    advance(d, 3); d.wait(20)
    houve = andar(d, passos) if passos else False
    d.wait(90)
    caixa = False
    if ler:
        d.press(ler, 4, 20); d.press("A", 4, 60); d.wait(120)
        caixa = d.box_visible() or placa_visivel(d)   # (17/12, etapa 2a) a placa usa a janela de placa do HGSS
    v.foto(f"{pasta}/{nome}.png")
    advance(d, 10); d.wait(40)
    w = rel(d.where())
    ok = (w == cond and not houve) if isinstance(cond, tuple) else caixa
    print(f"{nome:30} {w} {'batalha' if houve else ''} {'caixa' if caixa else ''} {'ok' if ok else 'FALHOU'}")
    return ok


def porta(v, nome, mapa, xy, entra, interior, sai, volta, pasta):
    """Entra pela porta (passo `entra` a partir de xy) e confere o interior; sai andando (`sai`) e confere a volta."""
    d = v.d
    v.ir(*L.gba(mapa, *xy), espera=40)
    advance(d, 3); d.wait(20)
    for _ in range(3):                                  # a boca da caverna (0x6E) dispara com o jogador ja no tile dela
        walk(d, [entra]); d.wait(120)
        if d.where() and d.where()[0] == interior:
            break
    d.wait(130); advance(d, 6); d.wait(60)
    dentro = d.where()
    v.foto(f"{pasta}/{nome}_dentro.png")
    for _ in range(4):
        walk(d, [sai]); d.wait(40)
        if d.where() and d.where()[0] != interior:
            break
    d.wait(250); advance(d, 6); d.wait(60)
    fora = rel(d.where())
    v.foto(f"{pasta}/{nome}_fora.png")
    ok = dentro is not None and dentro[0] == interior and fora in volta
    print(f"{nome:30} dentro {dentro} fora {fora} {'ok' if ok else 'FALHOU'}")
    return ok


def caverna(v, pasta):
    d = v.d
    ok_total = True
    for nome, (x, z), lado in CAVERNA_CASOS:
        v.ir(x, z, espera=40, mapa=CAVERNA); advance(d, 3); d.wait(20)
        d.press(lado, 4, 20); d.press("A", 4, 60); d.wait(150)
        caixa = d.box_visible()
        v.foto(f"{pasta}/{nome}.png")
        advance(d, 10); d.wait(40)
        print(f"{nome:30} {d.where()} {'caixa' if caixa else ''} {'ok' if caixa else 'FALHOU'}")
        ok_total &= caixa
    return ok_total


def epilogo(v, pasta):
    """O interior do epilogo pela prova (warp do PC direto para a camara) e a porta do corredor (16,29) de volta para a
    boca da caverna do cume."""
    d = v.d
    r = v.ir(16, 20, espera=60, mapa=EPILOGO); advance(d, 3)
    v.foto(f"{pasta}/epilogo_camara.png")
    dentro = d.where()
    for _ in range(12):
        walk(d, ["DOWN"]); d.wait(20)
        if d.where() and d.where()[0] != EPILOGO:
            break
    d.wait(250); advance(d, 6); d.wait(60)
    fora = rel(d.where())
    v.foto(f"{pasta}/epilogo_saida.png")
    ok = dentro is not None and dentro[0] == EPILOGO and fora in (("StormSummit", 7, 13), ("StormSummit", 7, 14))
    print(f"{'epilogo':30} dentro {dentro} saida {fora} {'ok' if ok else 'FALHOU'}")
    return ok


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    v.rom = rom
    ok_total = True
    for c in CASOS:
        ok_total &= caso(v, *c, pasta)
    ok_total &= porta(v, "porta_da_cabana", "StormRidge", (13, 38), "UP", CABANA, "DOWN",
                      (("StormRidge", 13, 37), ("StormRidge", 13, 38)), pasta)
    ok_total &= porta(v, "boca_da_caverna", "StormSummit", (7, 14), "UP", CAVERNA, "DOWN",
                      (("StormSummit", 7, 13), ("StormSummit", 7, 14)), pasta)
    ok_total &= caverna(v, pasta)
    ok_total &= epilogo(v, pasta)
    print("RESULTADO Storm Ridge/Summit:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    sys.exit(0 if main(*a[:3]) else 1)
