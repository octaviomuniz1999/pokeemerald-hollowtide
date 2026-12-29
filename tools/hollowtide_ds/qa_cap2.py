#!/usr/bin/env python3
"""QA do Cap. 2 no DS: Breezeport (Olivine) e o Teatro da Jay, a partir do estado salvo pelo qa_cap1.py na chegada.

1. Teatro fechado antes do festival (porta do ginasio de Olivine, 269,238);
2. a artista (270,240) comeca o festival; os 3 lampioes: casas do oeste (266,250), praca (277,262), beira do cais (276,271);
3. Teatro aberto (28/12, Teatro dos Ecos); mesa C (10,11), mesa A (4,11), mesa B (7,11): a cortina abre e a luta com o Jay
   comeca sozinha -> Echo Badge, com o Jay na plateia (5,11);
4. saida norte (Route 3 = Route 39) liberada.
Uso: qa_cap2.py ROM ESTADO_BREEZEPORT PASTA   (ROM do build com provas/qa_forte, a mesma do estado)
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from ds_driver import DS
from qa_cap1 import goto, face, fight, advance, walk

BREEZEPORT, TEATRO, ROUTE3 = 77, 138, 43                  # MAP_T26, MAP_T26GYM0101, MAP_R39
BZ_CELLS = [(8, 7), (9, 7), (8, 8), (9, 8)]
BZ_NPCS = {(270, 240), (266, 259), (280, 262), (279, 237), (262, 266), (279, 275), (273, 242), (299, 265), (289, 243),
           (286, 259), (284, 264)}
TE_CELLS, TE_MATRIX = [(0, 0)], 91
TE_NPCS = {(3, 13), (11, 13), (9, 15), (5, 11)}            # Linh, Yumi, o cartaz e o Jay depois de vencido


def bz(d, rom, out, goal, tag):
    return goto(d, rom, goal, BZ_CELLS, BREEZEPORT, out, tag, avoid=BZ_NPCS)


def te(d, rom, out, goal, tag):
    return goto(d, rom, goal, TE_CELLS, TEATRO, out, tag, avoid=TE_NPCS, matrix=TE_MATRIX)


def use(d, key, out, name, n=10):
    face(d, key); d.press("A", 4, 60); d.shot(f"{out}/{name}.png"); advance(d, n)


def main(rom, state, out):
    os.makedirs(out, exist_ok=True)
    ok = {}
    d = DS(rom)
    d.load(state); d.wait(30)
    ok["inicio"] = d.where()
    # 1. Teatro fechado
    bz(d, rom, out, (269, 240), "bz")
    d.press("UP", 16, 24); d.press("UP", 16, 24); d.wait(30); d.shot(f"{out}/1_teatro_fechado.png"); advance(d, 8)
    ok["teatro_fechado"] = d.where()
    # 2. artista e lampioes
    bz(d, rom, out, (270, 241), "bz"); use(d, "UP", out, "2_artista", 14)
    bz(d, rom, out, (267, 250), "bz"); use(d, "LEFT", out, "3_lampiao1")
    bz(d, rom, out, (278, 262), "bz"); use(d, "LEFT", out, "4_lampiao2")
    bz(d, rom, out, (277, 271), "bz"); use(d, "LEFT", out, "5_lampiao3", 12)
    # 3. Teatro
    bz(d, rom, out, (269, 239), "bz"); d.press("UP", 16, 24); d.wait(200)
    ok["teatro"] = d.where(); d.shot(f"{out}/6_teatro.png")
    if ok["teatro"] and ok["teatro"][0] == TEATRO:
        for alvo, nome in (((10, 11), "7_mesa_C"), ((4, 11), "8_mesa_A")):
            te(d, rom, out, alvo, "te"); face(d, "UP"); d.press("A", 4, 240); d.shot(f"{out}/{nome}.png"); advance(d, 5); d.wait(60)
        te(d, rom, out, (7, 11), "te"); face(d, "UP"); d.press("A", 4, 60); d.shot(f"{out}/9_mesa_B.png")
        for _ in range(30):                                # a cortina escurece a tela antes: luta e a tela fora do campo que dura
            d.press("A", 4, 45)
            if not d.top_is_field():
                d.wait(240)
                if not d.top_is_field():
                    break
        d.wait(200); d.shot(f"{out}/10_jay.png")
        if not d.top_is_field():
            fight(d, 40)
        for i in range(14):
            d.press("B", 4, 45)
            if i in (4, 9):
                d.shot(f"{out}/11_insignia_{i}.png")
        ok["jay"] = d.where()
        te(d, rom, out, (7, 17), "te"); d.press("DOWN", 16, 24); d.wait(200)
        ok["saiu_teatro"] = d.where()
        # 4. saida norte
        bz(d, rom, out, (279, 235), "bz")
        for _ in range(16):                                # o corredor ainda e Olivine ate y=224
            if d.where() and d.where()[0] == ROUTE3:
                break
            d.press("UP", 16, 24)
        d.wait(200)
        ok["route3"] = d.where(); d.shot(f"{out}/12_route3.png")
        d.save(f"{out}/route3.dst")                       # ponto de partida do qa_cp03a.py (bloco de teste)
    for k, v in ok.items():
        print(f"{k:14} {v}")
    good = ok.get("teatro_fechado", (0,))[0] == BREEZEPORT and ok.get("teatro", (0,))[0] == TEATRO and ok.get("route3", (0,))[0] == ROUTE3
    print("RESULTADO Breezeport:", "ok" if good else "FALHOU")


if __name__ == "__main__":
    main(*sys.argv[1:4])
