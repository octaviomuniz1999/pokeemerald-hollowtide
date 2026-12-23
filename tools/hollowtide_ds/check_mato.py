#!/usr/bin/env python3
"""Conferencia do mato alto (23/12): marca sem desenho e desenho sem marca.

Para cada bloco (do desenho de Lunia: matriz 0, 9x16 celulas a partir de (0,0); com --todos, todos os blocos de mapa
de a/0/6/5), compara os tiles com o comportamento de mato alto (0x02, onde aparece selvagem) com os tiles cobertos pelo
desenho do mato (material egrass: o centro do tile dentro de uma peca do egrass). Sai com 1 se houver diferenca.
Uso: check_mato.py ROM [--todos]
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import ndspy.rom, ndspy.narc
import nsbmd
from land_data import Land
from matrix import Matrix

MATO = 0x02


def cobertos(md):
    p = nsbmd.model_parts(md)
    nomes = [n for n, _ in p["materials"][0]]
    T = 1024                                          # 1 tile = 1024 (fx 12 bits com a escala dos modelos de mapa)
    out = set()
    for mi, si in p["sbc"][1]:
        if nomes[mi] != "egrass":
            continue
        for pg in nsbmd.polygons(nsbmd.decode_dl(p["shapes"][si][2])):
            v = pg["v"]
            for i in range(0, len(v) - 3, 4):
                xs = [a[0] / T + 16 for a in v[i:i + 4]]; zs = [a[2] / T + 16 for a in v[i:i + 4]]
                for x in range(int(min(xs)), int(max(xs)) + 1):
                    for z in range(int(min(zs)), int(max(zs)) + 1):
                        if min(xs) < x + 0.5 < max(xs) and min(zs) < z + 0.5 < max(zs) and 0 <= x < 32 and 0 <= z < 32:
                            out.add((x, z))
    return out


def main(rom, todos=False):
    r = ndspy.rom.NintendoDSRom.fromFile(rom)
    F = ndspy.narc.NARC(r.getFileByName("a/0/6/5")).files
    if todos:
        alvos = [(b, None) for b in range(len(F))]
    else:
        m = Matrix(ndspy.narc.NARC(r.getFileByName("a/0/4/1")).files[0])
        alvos = [(m.land[by * m.w + bx], (bx, by)) for by in range(16) for bx in range(9)]
    falta = sobra = 0
    for b, cel in alvos:
        try:
            l = Land(F[b])
            marca = {(i % 32, i // 32) for i, p in enumerate(l.perms) if p & 0xFF == MATO}
            des = cobertos(l.rest[:l.sizes[2]])
        except Exception:
            continue
        a, s = sorted(marca - des), sorted(des - marca)
        if a or s:
            base = (cel[0] * 32, cel[1] * 32) if cel else (0, 0)
            g = lambda t: [(x + base[0], z + base[1]) for x, z in t]
            print(f"bloco {b} celula {cel}: marca sem desenho {len(a)} {g(a)[:8]}{' ...' if len(a) > 8 else ''}; "
                  f"desenho sem marca {len(s)} {g(s)[:8]}{' ...' if len(s) > 8 else ''}")
            falta += len(a); sobra += len(s)
    print(f"RESULTADO mato: marca sem desenho {falta}, desenho sem marca {sobra} "
          + ("ok" if not (falta or sobra) else "FALHOU"))
    return not (falta or sobra)


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    sys.exit(0 if main(a[0], "--todos" in sys.argv) else 1)
