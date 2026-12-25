#!/usr/bin/env python3
"""Pecas de Goldenrod no desenho global (24/12, Ferralia nova, planta aprovada pelo diretor): rua com meio-fio, cerca de
postes, arco, trilho elevado, piso das fontes e o patio de cargas. Nada e criado: cada peca e a malha oficial de um bloco
do HeartGold (material, textura e u/v), transladada; a origem de cada uma esta em PECAS.

O desenho (mapa_grade, secao [pecas], em tiles do desenho global) diz o que vai onde:
  area X0 Z0 X1 Z1     regiao em que a calcada, a rua e as cercas usam as medidas de Goldenrod
  cruzamento X Z       marca do cruzamento 4x4 com o canto noroeste em (X, Z)
  arco X Z             arco da entrada sul (6 tiles de largura, canto noroeste)
  viaduto X Z N        N vaos de 8 tiles do trilho elevado, a partir de X (Z = linha de cima)
  anel X Z             piso em anel com o centro em (X, Z)
  trilho X0 X1 Z       trilho no chao (2,75 tiles de largura)
  trem X Z             o Magnet Train parado (canto do bloco 264)
  caixas X Z           tres caixas de carga em (X..X+2, Z)
Letras novas da grade (mapa_grade): s rua (andavel), k calcada com peca grande em cima (bloqueada), n/u porta de casa de
portao para o sul (0x6F) / para o norte (0x6E). O meio-fio sai sozinho na calcada encostada na rua.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import mapa_grade as mg
import nsbmd
from land_data import Land

TREM = ["linear_body07"] + [f"lambert{k}" for k in range(3, 15)]
COSTURA = {"ko_road_a", "ko_road_r1"}      # chao que avanca 1/16 de tile na divisa de bloco (mapa_global.SEAM_MATS)


def prims(blocos, b, mat):
    """(tipo, [(x, y, z, u, v, normal ou cor)]) das pecas do material no bloco oficial, em tiles."""
    l = Land(blocos[b]); m = nsbmd.Model(l.rest[:l.sizes[2]]); f = m.pos_scale / 16 / 4096
    for mt, sh in m.draws:
        if m.materials[mt] == mat:
            for p in nsbmd.polygons(nsbmd.decode_dl(m.dls[sh])):
                yield p["prim"], [(round(v[0] * f + 16, 3), round(v[1] * f, 3), round(v[2] * f + 16, 3), v[3], v[4], v[5])
                                  for v in p["v"]]


def dentro(x0, x1, z0, z1):
    return lambda t: x0 <= min(a[0] for a in t) and max(a[0] for a in t) <= x1 and \
        z0 <= min(a[2] for a in t) and max(a[2] for a in t) <= z1


def copia(m, blocos, bloco, mat, filtro, dx, dz, dy=0.0, destino=None):
    """Pecas oficiais transladadas; o filtro vale por face. Cor de vertice (as caixas do bloco 499 nao tem normal): branca."""
    for tipo, v in prims(blocos, bloco, mat):
        n = v[0][5][1] if v[0][5] and v[0][5][0] == 0x21 else mg.BRANCO
        q = [a[:5] for a in v]
        if tipo == 1:
            out = [q[k:k + 4] for k in range(0, len(q), 4)]
        elif tipo == 0:
            out = [q[k:k + 3] + [q[k + 2]] for k in range(0, len(q), 3)]
        elif tipo == 3:
            out = [[q[k], q[k + 1], q[k + 3], q[k + 2]] for k in range(0, len(q) - 3, 2)]
        else:
            out = [(q[k:k + 3] if k % 2 == 0 else [q[k + 1], q[k], q[k + 2]]) for k in range(len(q) - 2)]
            out = [t + [t[2]] for t in out]
        for t in out:
            if filtro(t):
                m.quad(destino or mat, [(c[0] + dx, c[1] + dy, c[2] + dz, c[3], c[4]) for c in t], n)


def ruas(m, calcada, rua, meio, h=1.0):
    """Calcada (ko_land_a na escala do HGSS: 64 px em 3 tiles), rua (ko_road_a) e meio-fio (ko_road_r1). calcada: {altura
    da camada: tiles}; coordenadas da area."""
    fora = rua | meio
    k = 1024 / 3
    for y, cells in sorted(calcada.items()):
        for x0, z0, x1, z1 in mg.rects(cells - fora):
            u = lambda a: k * (a - 15); v = lambda a: k * (a - 16)
            m.quad("road01", [(x0, y, z1, u(x0), v(z1)), (x1, y, z1, u(x1), v(z1)), (x1, y, z0, u(x1), v(z0)), (x0, y, z0, u(x0), v(z0))])
    for r in mg.rects(rua):
        m.flat("ko_road_a", r, h)
    for r in mg.rects(fora, 8):
        m.flat("ko_road_a", r, h - 0.03)
    for x, z in sorted(meio):
        d = [(a, b) for a, b in ((0, -1), (0, 1), (-1, 0), (1, 0)) if (x + a, z + b) in rua]
        cantos = ((x, z), (x + 1, z), (x + 1, z + 1), (x, z + 1))
        q = []
        if len(d) == 1:                            # reto: u 15,6 do lado da rua, 0,4 do lado da calcada
            a, b = d[0]
            base = x if b else z
            for px, pz in cantos:
                lado = ((px - x - .5) * a + (pz - z - .5) * b) > 0
                q.append((px, h, pz, 250 if lado else 6, 256 * ((px if b else pz) - base) + 256 * (base % 2)))
        elif len(d) == 2:                          # quina da calcada com rua em dois lados (bloco 41, (4,22): norte e leste)
            a = next(p for p, _ in d if p); b = next(p for _, p in d if p)
            for px, pz in cantos:
                fx, fz = (px - x if a > 0 else 1 - (px - x)), (pz - z if b < 0 else 1 - (pz - z))
                q.append((px, h, pz, 260 + 245 * fz, 252 - 248 * fx))
        else:                                      # rua so na diagonal (bloco 41, (15,18): sudoeste)
            a, b = next((a, b) for a in (-1, 1) for b in (-1, 1) if (x + a, z + b) in rua)
            for px, pz in cantos:
                fx, fz = (1 - (px - x) if a < 0 else px - x), (pz - z if b > 0 else 1 - (pz - z))
                q.append((px, h, pz, 259 + 246 * (1 - fz), 259 + 249 * (1 - fx)))
        m.quad("ko_road_r1", mg.ccw(q))


def cercas(m, F, h=1.0):
    """ko_fence_a como nos blocos 38-43: um quad inclinado por tile, com a corrente para o poste vizinho."""
    for x, z in sorted(F):
        e, d = (x - 1, z) in F, (x + 1, z) in F
        u0, u1, v0 = (0, 256, 0) if e and d else (0, 256, 256) if d else (256, 0, 256) if e else (256, 512, 256)
        m.quad("fence_b", [(x, h + .271, z + .916, u0, v0 + 256), (x + 1, h + .271, z + .916, u1, v0 + 256),
                           (x + 1, h + .979, z + .209, u1, v0), (x, h + .979, z + .209, u0, v0)])


def p_cruzamento(m, bl, x, z):
    copia(m, bl, 41, "ko_roadline_", dentro(5, 9, 18.5, 22.5), x - 5, z - 18.5)


def p_arco(m, bl, x, z):
    copia(m, bl, 41, "wak_h01_a", dentro(4, 10, 29.5, 31), x - 4, z - 29)
    copia(m, bl, 41, "h_kage_lm1", dentro(4, 10.6, 29.5, 33), x - 4, z - 29)


def p_viaduto(m, bl, x, z, n):
    for k in range(int(n)):
        for mat in ("bb_ko_opass", "lambert74"):
            copia(m, bl, 39, mat, dentro(17.9, 26.1, 24, 30), x - 18 + 8 * k, z - 24)
        copia(m, bl, 39, "ko_foot_ko_foot", dentro(25, 28, 24, 30), x - 22 + 8 * k, z - 24)


def p_anel(m, bl, x, z):
    copia(m, bl, 43, "ko_land_b", dentro(22.8, 28.2, 4.8, 10.2), x - 25.5, z - 7.5)


def p_trilho(m, bl, x0, x1, z):
    while x0 < x1:                                 # lambert74 (textura senro_out): 128 de u por tile, partido a cada 8
        xb = min(x1, (x0 // 8 + 1) * 8)
        m.quad("lambert74", [(x0, 1.05, z + 2.75, 128 * x0, 512), (xb, 1.05, z + 2.75, 128 * xb, 512),
                             (xb, 1.05, z, 128 * xb, 0), (x0, 1.05, z, 128 * x0, 0)])
        x0 = xb


def p_trem(m, bl, x, z):
    for mat in TREM:
        copia(m, bl, 264, mat, lambda t: True, x, z, 1.05, "t_" + mat)


def p_caixas(m, bl, x, z):
    copia(m, bl, 499, "aji_box01", dentro(19, 22, 9.5, 10.3), x - 19, z - 9.3, .1, "t_aji_box01")


PECAS = {"cruzamento": p_cruzamento, "arco": p_arco, "viaduto": p_viaduto, "anel": p_anel, "trilho": p_trilho,
         "trem": p_trem, "caixas": p_caixas}


def desenhar(mesh, g, blocos):
    """Troca, na area, a calcada e as cercas do gerador pelas de Goldenrod e poe a rua e as pecas da secao [pecas]."""
    area = next((a for n, a in g.get("pecas", ()) if n == "area"), None)
    if not area:
        return mesh
    ax, az, bx, bz = map(int, area)
    na = lambda vs: ax <= sum(a[0] for a in vs) / len(vs) < bx and az <= sum(a[2] for a in vs) / len(vs) < bz
    t = g["tiles"]
    calcada = {}
    for vs, _ in mesh.quads.get("road01", []):
        if na(vs):
            y = round(max(a[1] for a in vs), 3)
            calcada.setdefault(y, set()).update((x - ax, z - az) for z in range(round(min(a[2] for a in vs)), round(max(a[2] for a in vs)))
                                                for x in range(round(min(a[0] for a in vs)), round(max(a[0] for a in vs))))
    for mat in ("road01", "fence_b"):
        if mat in mesh.quads:
            mesh.quads[mat] = [q for q in mesh.quads[mat] if not na(q[0])]
            if not mesh.quads[mat]:
                del mesh.quads[mat]
    cel = lambda cs: {(x - ax, z - az) for z in range(az, bz) for x in range(ax, bx) if t[z][x] in cs}
    rua = cel("s")
    rua |= {(x, z) for x, z in cel("><^_") if any((x + a, z + b) in rua for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1)))}
    meio = {(x, z) for x, z in cel("=S") if any((x + a, z + b) in rua for a in (-1, 0, 1) for b in (-1, 0, 1))}
    m = mg.Mesh()
    ruas(m, calcada, rua, meio)
    cercas(m, cel("c"))
    for nome, a in g["pecas"]:
        if nome != "area":
            v = [float(k) for k in a]
            PECAS[nome](m, blocos, *((v[0] - ax, v[1] - ax, v[2] - az) if nome == "trilho" else (v[0] - ax, v[1] - az, *v[2:])))
    for mat, qs in m.quads.items():
        for vs, n in qs:
            w = [(x + ax, y, z + az, u, v) for x, y, z, u, v in vs]
            if na(w):                              # o vao do trilho que passa da area nao e visto de lugar nenhum
                mesh.quad(mat, w, n)
    return mesh


def doador(blocos, b, nomes):
    """Bloco doador com os materiais pedidos renomeados (t_NOME): os nomes do Maya (lambert5) se repetem entre blocos."""
    l = Land(blocos[b]); p = nsbmd.model_parts(l.rest[:l.sizes[2]]); a, t, c = p["materials"]
    assert set(nomes) <= {n for n, _ in a}, (b, nomes)
    p["materials"] = ([("t_" + n if n in nomes else f"x{b}_{i}", d) for i, (n, d) in enumerate(a)], t, c)
    p["mat_orders"] = (None, None, None)
    md = nsbmd.build_model(p)
    l.rest = md + l.rest[l.sizes[2]:]; l.sizes[2] = len(md)
    return l.pack()


def texturas(blocos, b, nomes):
    """Nomes das texturas e paletas que os materiais usam (para o texturas_area do land.json)."""
    l = Land(blocos[b]); a, t, c = nsbmd.model_parts(l.rest[:l.sizes[2]])["materials"]
    usa = {k for k, (n, _) in enumerate(a) if n in nomes}
    return sorted({n for lst in (t, c) for n, ix, _ in lst if usa & set(ix)})


if __name__ == "__main__":                         # pecas_goldenrod.py ROM: texturas para o land.json
    import ndspy.rom, ndspy.narc
    fs = [bytes(f) for f in ndspy.narc.NARC(ndspy.rom.NintendoDSRom.fromFile(sys.argv[1]).getFileByName("a/0/6/5")).files]
    print("264:", texturas(fs, 264, TREM)); print("499:", texturas(fs, 499, ["aji_box01"]))
