#!/usr/bin/env python3
"""Emendas do desenho do mapa de Lunia (mapa_voo.py): compara os pixels das bordas de cada par de casas vizinhas.

Uma emenda e descontinua quando 3 ou mais pixels da borda nao tem a mesma cor do outro lado (folga de 1 px). So entram
pixels de terreno (estradas e blocos de cidade, com o contorno, ficam de fora). Mede o mapa de Lunia na ROM montada e,
como referencia, o desenho de Johto/Kanto na ROM original: as descontinuidades de Lunia so podem ser pares que tambem
aparecem no desenho oficial.
Uso: qa_emendas.py ROM_MONTADA ROM_ORIGINAL"""
import os, sys
import numpy as np
import ndspy.rom
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mapa_voo as M

TERRENO = sorted(M.TERRENO)                 # estradas, blocos e montanhas (objetos) ficam de fora


def emendas(arte, m):
    """(emendas medidas, [(x, y, lado, pixels)] descontinuas)."""
    img = arte.monta(m)
    vale = np.isin(img, TERRENO)
    n, ruins = 0, []
    for y in range(m.shape[0]):
        for x in range(m.shape[1]):
            for lado, dx, dy in (("direita", 1, 0), ("baixo", 0, 1)):
                if x + dx >= m.shape[1] or y + dy >= m.shape[0]:
                    continue
                if dx:
                    i = (slice(y * 8, y * 8 + 8), x * 8 + 7), (slice(y * 8, y * 8 + 8), x * 8 + 8)
                else:
                    i = (y * 8 + 7, slice(x * 8, x * 8 + 8)), (y * 8 + 8, slice(x * 8, x * 8 + 8))
                ok = vale[i[0]] & vale[i[1]]
                if not ok.any():
                    continue
                a, b = np.where(ok, img[i[0]], 0), np.where(ok, img[i[1]], 0)
                d = int(M.desencontro(a, b))
                n += 1
                if d >= 3:
                    ruins.append((x, y, lado, d))
    return n, ruins


def main(rom, original):
    lunia = M.Arte(ndspy.rom.NintendoDSRom.fromFile(rom))
    johto = M.Arte(ndspy.rom.NintendoDSRom.fromFile(original))
    nj, rj = emendas(johto, johto.folha[:M.H, :M.W])
    nl, rl = emendas(lunia, lunia.folha[:M.H, :M.W])
    print(f"Johto/Kanto oficial: {len(rj)} descontinuas em {nj} emendas ({100 * len(rj) / nj:.1f}%)")
    print(f"Lunia:               {len(rl)} descontinuas em {nl} emendas ({100 * len(rl) / nl:.1f}%)")
    # cada descontinuidade de Lunia tem de existir no desenho oficial: um par oficial com as mesmas cores nas duas bordas
    # (nos pixels que a estrada ou o bloco nao cobrem)
    horiz, vert = M.pares_oficiais(johto)

    def bordas(a, b, lado):
        return (a[:, 7], b[:, 0]) if lado == "direita" else (a[7], b[0])
    oficiais = {}
    for lado, par in (("direita", horiz), ("baixo", vert)):
        q = np.array([np.concatenate(bordas(np.frombuffer(a, np.uint8).reshape(8, 8),
                                            np.frombuffer(b, np.uint8).reshape(8, 8), lado)) for a, b in par])
        oficiais[lado] = q
    fora = []
    for x, y, lado, d in rl:
        a = lunia.pix(int(lunia.folha[y, x]))
        b = lunia.pix(int(lunia.folha[y + (lado == "baixo"), x + (lado == "direita")]))
        e = np.concatenate(bordas(a, b, lado))
        ok = np.isin(e[:8], TERRENO) & np.isin(e[8:], TERRENO)
        vale = np.concatenate([ok, ok])
        if not (oficiais[lado][:, vale] == e[vale]).all(1).any():
            fora.append((x, y, lado, d))
    for x, y, lado, d in fora:
        print(f"ERRO casa ({x},{y}) com a de {lado}: {d} px sem continuidade, par que nao existe no desenho oficial")
    print(f"RESULTADO qa_emendas ({len(fora)} erradas):", "FALHOU" if fora else "ok")
    return 1 if fora else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.environ["ROM_BASE"]))
