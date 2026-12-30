#!/usr/bin/env python3
"""Conferencia das pecas de borda (23/12): a linha da borda tem de separar os dois materiais certos.

Le os modelos dos blocos do desenho de Lunia (matriz 0, 9x16 celulas a partir de (0,0)) e monta, tile a tile, o chao
que aparece por cima (caminho = road01/ko_land_a; agua = sea_on; ponte = bridge_c/bridge_b; o resto, grama). Depois, para cada peca de borda:
- borda do caminho (road01_r, ko_land_r1; as faixas retas, u 6 na grama -> 250 no caminho): alem da ponta u 250 da
  peca tem de haver caminho (ou a peca esta num tile de caminho: a faixa espelhada) e alem da ponta u 6, nao. A
  "risca" de Tidemouth (duas meias faixas, u 250 -> 128, numa grama de 1 tile entre dois caminhos) tem caminho alem
  da ponta da grama.
- margem da agua (pond_line, sea_line02; v atravessa a margem): 0,6 tile para um lado da peca tem de ser agua e para
  o outro, nao (margem solta no meio da agua ou da terra).
- ponta solta: onde a linha do meio de uma faixa reta (u 128) acaba, ou continua em outra peca de borda (faixa,
  meia-esquadria, canto), ou a divisa caminho/grama acaba ali tambem (ou passa a ter outra altura: parede, degrau);
  senao a borda termina sem canto.
As classes do chao vem dos materiais do gerador (road01, sea_on, grass01): na HeartGold original o mar tem outros
materiais e a parte da margem nao se aplica (a da borda do caminho da zero la). Sai com 1 se houver peca errada.
Uso: check_bordas.py ROM [--lista] [--detalhe]
"""
import os, sys, math, collections
sys.path.insert(0, os.path.dirname(__file__))
import ndspy.rom, ndspy.narc
import nsbmd
from land_data import Land
from matrix import Matrix

T = 1024
CAMINHO = {"road01", "ko_land_a", "t_road01"}
BORDA_CAMINHO = {"road01_r", "ko_land_r1", "t_road01_r"}
MARGEM = {"pond_line", "sea_line02"}
MARGEM_D = 0.6                        # a margem do gerador fica junto da aresta agua/terra


def pecas_de(pg):
    v, pr = pg["v"], pg["prim"]
    if pr == 0:
        return [v[i:i + 3] for i in range(0, len(v) - 2, 3)]
    if pr == 1:
        return [v[i:i + 4] for i in range(0, len(v) - 3, 4)]
    if pr == 2:
        return [v[i:i + 3] for i in range(len(v) - 2)]
    return [v[i:i + 4] for i in range(0, len(v) - 3, 2)]


def afim(pts):
    """Coeficientes (a, b, c) de q = a*x + b*z + c pelos 3 primeiros pontos distintos [(x, z, q)]; None se degenerado."""
    uniq = []
    for p in pts:
        if all(abs(p[0] - q[0]) > 1e-6 or abs(p[1] - q[1]) > 1e-6 for q in uniq):
            uniq.append(p)
    for i in range(len(uniq)):
        for j in range(i + 1, len(uniq)):
            for k in range(j + 1, len(uniq)):
                (x1, z1, q1), (x2, z2, q2), (x3, z3, q3) = uniq[i], uniq[j], uniq[k]
                det = (x2 - x1) * (z3 - z1) - (x3 - x1) * (z2 - z1)
                if abs(det) > 1e-9:
                    a = ((q2 - q1) * (z3 - z1) - (q3 - q1) * (z2 - z1)) / det
                    b = ((x2 - x1) * (q3 - q1) - (x3 - x1) * (q2 - q1)) / det
                    return a, b, q1 - a * x1 - b * z1
    return None


def main(rom, lista=False, detalhe=False):
    r = ndspy.rom.NintendoDSRom.fromFile(rom)
    F = ndspy.narc.NARC(r.getFileByName("a/0/6/5")).files
    m = Matrix(ndspy.narc.NARC(r.getFileByName("a/0/4/1")).files[0])
    chao = {}                                    # (x, z) global -> (altura, classe) do chao de cima
    ponte = []                                   # retangulos das tabuas (x0, z0, x1, z1)
    bordas = []                                  # (material, [(x, y, z, u, v)]) em tiles globais
    for by in range(16):
        for bx in range(9):
            b = m.land[by * m.w + bx]
            if b >= len(F):                      # celula vazia (na HeartGold original, parte dessa regiao)
                continue
            l = Land(F[b])
            p = nsbmd.model_parts(l.rest[:l.sizes[2]])
            nomes = [n for n, _ in p["materials"][0]]
            for mi, si in p["sbc"][1]:
                mat = nomes[mi]
                for pg in nsbmd.polygons(nsbmd.decode_dl(p["shapes"][si][2])):
                    for pc in pecas_de(pg):
                        vs = [(a[0] / T + 16 + bx * 32, a[1] / T, a[2] / T + 16 + by * 32, a[3], a[4]) for a in pc]
                        if mat in BORDA_CAMINHO or mat in MARGEM:
                            bordas.append((mat, vs))
                        ys = {round(a[1], 3) for a in vs}
                        if mat in ("bridge_b", "bridge_c") and len(ys) == 1:    # ponte: a viga acaba no meio do tile
                            ponte.append((min(a[0] for a in vs), min(a[2] for a in vs), max(a[0] for a in vs), max(a[2] for a in vs)))
                        if len(ys) != 1 or mat not in CAMINHO | {"sea_on", "grass01", "grass01_a", "grass01gs"}:
                            continue
                        y = vs[0][1]
                        cls = "caminho" if mat in CAMINHO else "agua" if mat == "sea_on" else "grama"
                        xs = [a[0] for a in vs]; zs = [a[2] for a in vs]
                        for x in range(int(math.floor(min(xs))), int(math.ceil(max(xs)))):
                            for z in range(int(math.floor(min(zs))), int(math.ceil(max(zs)))):
                                if min(xs) < x + 0.5 < max(xs) and min(zs) < z + 0.5 < max(zs):
                                    # agua fica 0,5 abaixo do chao: conta pela superficie + 0,5
                                    yy = y + 0.5 if cls == "agua" else y
                                    if (x, z) not in chao or yy > chao[(x, z)][0] + 1e-3:
                                        chao[(x, z)] = (yy, cls)
    na_ponte = lambda x, z: any(a <= x <= c and b <= z <= d for a, b, c, d in ponte)
    classe = lambda x, z: chao.get((int(math.floor(x)), int(math.floor(z))), (0, "fora"))[1]
    altura = lambda x, z: chao.get((int(math.floor(x)), int(math.floor(z))), (None, ""))[0]
    erros = collections.defaultdict(list)
    tile = lambda x, z: (int(math.floor(x)), int(math.floor(z)))

    def geometria(vs):
        """Perfil da faixa reta: direcao (nx, nz) em que u cresce (para o caminho), centro, pontas u 6 e u 250."""
        f = afim([(a[0], a[2], a[3]) for a in vs])
        if not f or math.hypot(f[0], f[1]) < 1e-6:
            return None
        a_, b_, c_ = f
        g = math.hypot(a_, b_); nx, nz = a_ / g, b_ / g
        cx = sum(a[0] for a in vs) / len(vs); cz = sum(a[2] for a in vs) / len(vs)
        q0 = a_ * cx + b_ * cz + c_
        pg_ = (cx + nx * (6 - q0) / g, cz + nz * (6 - q0) / g)
        pc_ = (cx + nx * (250 - q0) / g, cz + nz * (250 - q0) / g)
        return nx, nz, cx, cz, pg_, pc_
    # faixas espelhadas (no tile de caminho, ao lado de grama de 1 tile): (tile, lado para onde a grama dela olha)
    espelhadas = set()
    for mat, vs in bordas:
        if mat in BORDA_CAMINHO and min(a[3] for a in vs) <= 255:
            ge = geometria(vs)
            if ge and classe(ge[2], ge[3]) == "caminho":
                espelhadas.add((tile(ge[2], ge[3]), round(-ge[0]), round(-ge[1])))
                if os.environ.get("DBG"):
                    print("esp", mat, tile(ge[2], ge[3]), [tuple(round(c, 2) for c in a) for a in vs])
    soltas = collections.defaultdict(list)
    tri_por_tile = collections.defaultdict(list)
    for mat, vs in bordas:
        if mat in BORDA_CAMINHO:
            pts = [(a[0], a[2]) for a in vs]
            for k in range(1, len(pts) - 1):
                tr = (pts[0], pts[k], pts[k + 1])
                xs = [p[0] for p in tr]; zs = [p[1] for p in tr]
                for x in range(int(math.floor(min(xs) - 0.01)), int(math.floor(max(xs) + 0.01)) + 1):
                    for z in range(int(math.floor(min(zs) - 0.01)), int(math.floor(max(zs) + 0.01)) + 1):
                        tri_por_tile[(x, z)].append(tr)

    def coberto(x, z):
        for (x1, z1), (x2, z2), (x3, z3) in tri_por_tile.get(tile(x, z), ()):
            d = (z2 - z3) * (x1 - x3) + (x3 - x2) * (z1 - z3)
            if abs(d) < 1e-9:
                continue
            l1 = ((z2 - z3) * (x - x3) + (x3 - x2) * (z - z3)) / d
            l2 = ((z3 - z1) * (x - x3) + (x1 - x3) * (z - z3)) / d
            if min(l1, l2, 1 - l1 - l2) > -1e-3:
                return True
        return False
    for mat, vs in bordas:
        if mat in BORDA_CAMINHO:
            us = [a[3] for a in vs]
            if min(us) > 255:                    # pecas de canto (o quarto da textura com a quina): sem linha reta
                continue
            # faixa reta: o perfil vai de u 250 (junto do caminho) a u 6 (grama). Uma peca que para em u 128 dos
            # dois lados (meia faixa) desenha so a linha escura no meio, sem a grama: a risca de Tidemouth
            ge = geometria(vs)
            if not ge:
                continue
            nx, nz, cx, cz, pg_, pc_ = ge
            s1 = classe(pc_[0] + nx * 0.3, pc_[1] + nz * 0.3)        # alem da ponta do caminho: caminho
            p2 = (pg_[0] - nx * 0.3, pg_[1] - nz * 0.3)
            s2 = classe(*p2)                                          # alem da ponta da grama: nao caminho
            if classe(cx, cz) == "caminho":      # faixa espelhada, no tile de caminho (grama de 1 tile ao lado)
                s1 = "caminho"
            if s2 == "caminho" and (tile(*p2), round(nx), round(nz)) in espelhadas:
                s2 = "grama (faixa espelhada)"   # do outro lado, a faixa espelhada vira a grama para ca
            distintos = {(round(a[0], 3), round(a[2], 3)) for a in vs}
            if len(distintos) == 3 and min(us) < 64 and not (s1 == "caminho" and s2 != "caminho"):
                # triangulo da meia-esquadria (canto): a ponta u 6 e um vertice; em volta dele tem de haver grama e
                # em volta do vertice de u maior, caminho. A meia faixa da risca (u 250 -> 128) nao chega a grama
                v6 = min(vs, key=lambda a: a[3]); v250 = max(vs, key=lambda a: a[3])
                perto = lambda a: {classe(a[0] + dx, a[2] + dz) for dx in (-0.1, 0.1) for dz in (-0.1, 0.1)}
                if perto(v6) - {"caminho"} and "caminho" in perto(v250):
                    continue
            if not (s1 == "caminho" and s2 != "caminho" or "fora" in (s1, s2)):
                erros[mat].append((round(cx, 2), round(cz, 2), s1, s2, round(min(us)), round(max(us))))
                continue
            # ponta solta: a linha do meio da faixa (u 128) tem de continuar em outra peca de borda (faixa, esquadria
            # ou canto) enquanto a divisa caminho/grama continua; senao a borda "termina no nada"
            if not (min(us) < 128 < max(us)):
                continue
            seg = []
            n_ = len(vs)
            for k in range(n_):
                a, b = vs[k], vs[(k + 1) % n_]
                if (a[3] - 128) * (b[3] - 128) < 0 or a[3] == 128:
                    t = (128 - a[3]) / (b[3] - a[3]) if b[3] != a[3] else 0
                    seg.append((a[0] + t * (b[0] - a[0]), a[2] + t * (b[2] - a[2])))
            seg = sorted(set((round(x, 4), round(z, 4)) for x, z in seg))
            if len(seg) < 2:
                continue
            pa, pb = seg[0], seg[-1]
            L_ = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
            if L_ < 1e-3:
                continue
            tx, tz = (pb[0] - pa[0]) / L_, (pb[1] - pa[1]) / L_
            for (ox, oz), sg in ((pa, -1), (pb, 1)):
                bx_, bz_ = ox + sg * tx * 0.05, oz + sg * tz * 0.05
                if coberto(bx_, bz_):
                    continue
                # amostras alem da ponta: o lado do caminho e o da grama, cada um na distancia (da linha u 128) em
                # que a faixa os toca: na faixa de sempre (no tile de grama), a grama e o proprio tile e o caminho fica
                # logo alem da ponta u 250; na espelhada (no tile de caminho), o contrario
                if classe(cx, cz) == "caminho":
                    dc = 0.0
                    dg = -(math.hypot(pg_[0] - cx, pg_[1] - cz) + 0.1)
                else:
                    dg = 0.0
                    dc = math.hypot(pc_[0] - cx, pc_[1] - cz) + 0.1
                # (cx, cz) fica na linha u 128 so na faixa inteira; ajusta pela distancia do centro a essa linha
                u_c = sum(a[3] for a in vs) / len(vs)
                off = (u_c - 128) * math.hypot(pc_[0] - pg_[0], pc_[1] - pg_[1]) / 244
                lado_c = classe(bx_ + nx * (dc + off), bz_ + nz * (dc + off))
                lado_g = classe(bx_ + nx * (dg + off), bz_ + nz * (dg + off))
                # so conta divisa na mesma altura da peca: com outra altura ali ha parede/degrau, nao borda
                yp = sum(a[1] for a in vs) / len(vs)
                mesma = lambda px, pz: altura(px, pz) is not None and abs(altura(px, pz) - yp) < 0.1
                if lado_c == "caminho" and lado_g == "grama" and \
                        mesma(bx_ + nx * (dc + off), bz_ + nz * (dc + off)) and \
                        mesma(bx_ + nx * (dg + off), bz_ + nz * (dg + off)):
                    soltas[mat].append((round(bx_, 2), round(bz_, 2)))
            continue
        f = afim([(a[0], a[2], a[4]) for a in vs])
        if not f or math.hypot(f[0], f[1]) < 1e-6:
            continue
        a_, b_, c_ = f
        g = math.hypot(a_, b_); nx, nz = a_ / g, b_ / g           # direcao em que v cresce (atravessa a margem)
        cx = sum(a[0] for a in vs) / len(vs); cz = sum(a[2] for a in vs) / len(vs)
        s1, s2 = classe(cx + nx * MARGEM_D, cz + nz * MARGEM_D), classe(cx - nx * MARGEM_D, cz - nz * MARGEM_D)
        ok = (s1 == "agua") != (s2 == "agua") or "fora" in (s1, s2)
        if not ok and s1 == s2 == "agua":                          # espuma no pe da ponte: agua de um lado, tabua do outro
            ok = na_ponte(cx + nx * MARGEM_D, cz + nz * MARGEM_D) != na_ponte(cx - nx * MARGEM_D, cz - nz * MARGEM_D)
        if not ok:
            erros[mat].append((round(cx, 2), round(cz, 2), s1, s2, 0, 0))
    for mat, v in sorted(soltas.items()):
        tiles = sorted({tile(*e) for e in v})
        print(f"{mat}: {len(v)} ponta(s) solta(s) em {len(tiles)} tile(s): {tiles if lista else tiles[:30]}"
              f"{'' if lista or len(tiles) <= 30 else ' ...'}")
    print(f"RESULTADO pontas: {sum(len(v) for v in soltas.values())} ponta(s) de borda sem continuacao nem canto")
    total = sum(len(v) for v in erros.values()) + sum(len(v) for v in soltas.values())
    for mat, v in sorted(erros.items()):
        tiles = sorted({(int(e[0]), int(e[1])) for e in v})
        if detalhe:
            for e in sorted(v):
                print("   ", e)
        print(f"{mat}: {len(v)} peca(s) em {len(tiles)} tile(s): {tiles if lista else tiles[:30]}"
              f"{'' if lista or len(tiles) <= 30 else ' ...'}")
    print(f"RESULTADO bordas: {total} peca(s) de borda que nao separam os materiais certos "
          + ("ok" if not total else "FALHOU"))
    return total == 0


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    sys.exit(0 if main(a[0], "--lista" in sys.argv, "--detalhe" in sys.argv) else 1)
