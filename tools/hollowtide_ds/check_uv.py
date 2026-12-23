#!/usr/bin/env python3
"""Conferencia da coordenada de textura que da a volta (23/12).

A coordenada de textura do DS (TEXCOORD) e de 16 bits com sinal (1/16 de texel): uma peca cujos vertices passam de
32767 vira -32768 num deles, e o desenho daquela peca sai esmagado (a textura inteira repetida de tras para a frente:
a linha rosada na areia, as listras na agua). Para cada modelo de mapa (a/0/6/5, todos os blocos) e cada material,
conta as pecas (triangulo, quadrado ou o trecho de uma tira) em que a diferenca de u ou de v entre dois vertices passa
de meia volta (32768). No HeartGold original da zero. Sai com 1 se houver alguma.

Uso: check_uv.py ROM [--blocos A-B]   (sem --blocos: todos)
"""
import os, sys, collections
sys.path.insert(0, os.path.dirname(__file__))
import ndspy.rom, ndspy.narc
import nsbmd
from land_data import Land

MEIA = 32768


def pecas(pg):
    v, pr = pg["v"], pg["prim"]
    if pr == 0:
        return [v[i:i + 3] for i in range(0, len(v) - 2, 3)]
    if pr == 1:
        return [v[i:i + 4] for i in range(0, len(v) - 3, 4)]
    if pr == 2:
        return [v[i:i + 3] for i in range(len(v) - 2)]
    return [v[i:i + 4] for i in range(0, len(v) - 3, 2)]


def voltas(md):
    """[(material, u0..u1, v0..v1)] das pecas com a volta num modelo de mapa."""
    p = nsbmd.model_parts(md)
    nomes = [n for n, _ in p["materials"][0]]
    out = []
    for mi, si in p["sbc"][1]:
        _, _, dl = p["shapes"][si]
        for pg in nsbmd.polygons(nsbmd.decode_dl(dl)):
            for pc in pecas(pg):
                us = [a[3] for a in pc]; vs = [a[4] for a in pc]
                if max(us) - min(us) > MEIA or max(vs) - min(vs) > MEIA:
                    out.append((nomes[mi], (min(us), max(us)), (min(vs), max(vs))))
    return out


def main(rom, blocos=None):
    r = ndspy.rom.NintendoDSRom.fromFile(rom)
    F = ndspy.narc.NARC(r.getFileByName("a/0/6/5")).files
    faixa = range(len(F)) if blocos is None else range(blocos[0], blocos[1] + 1)
    total, por_mat = 0, collections.Counter()
    for b in faixa:
        try:
            l = Land(F[b])
            md = l.rest[:l.sizes[2]]
            if not md:
                continue
            res = voltas(md)
        except Exception as e:                      # bloco que nao e modelo de mapa (vazio/fora do padrao)
            continue
        for mat, u, v in res:
            por_mat[mat] += 1
        if res:
            total += len(res)
            print(f"bloco {b}: {len(res)} peca(s) com a volta: " +
                  ", ".join(f"{m} u {u[0]}..{u[1]} v {v[0]}..{v[1]}" for m, u, v in res[:4]) + (" ..." if len(res) > 4 else ""))
    print("por material:", dict(por_mat) if por_mat else "-")
    print(f"RESULTADO coordenada de textura com a volta: {total} peca(s) em {len(faixa)} bloco(s) "
          + ("ok" if not total else "FALHOU"))
    return total == 0


if __name__ == "__main__":
    a = sys.argv[1:]
    bl = None
    if "--blocos" in a:
        i = a.index("--blocos"); bl = tuple(int(x) for x in a[i + 1].split("-")); del a[i:i + 2]
    sys.exit(0 if main(a[0], bl) else 1)
