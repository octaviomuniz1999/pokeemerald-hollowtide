#!/usr/bin/env python3
"""Gerador de interior por grade de texto: a estufa do Nevard (T07GYM0101, matriz 258, 2 blocos de 32x32).

Entrada: grade 21x46 (hollowtide_ds/patches/content/estufa_nevard.txt), uma letra por tile:
  #  parede (alta, base de pedra, vidro azul-claro, vigas)      .  piso (a nave central de 3 tiles e de tabuas)
  B  canteiro 6x6 (verde ou seco, conforme a comporta)           C  canal (vala seca ou agua)
  D  passarela (recolhida = tabuas em pe na borda; aberta = deck)  W  comporta (roda; 1, 2, 3 de sul para norte)
  P  palco     J T M N  treinadores e Nevard (so piso)          E  tapete de saida (3 tiles)
Cada canal (faixa de linhas C) e uma comporta: da faixa mais ao sul para a mais ao norte, 1, 2, 3. Os canteiros
pertencem a faixa de canal imediatamente ao norte deles (os do palco, a ultima); as rodas, na ordem de sul para norte.
Do desenho saem, por celula (bloco) e por conjunto de comportas abertas: o modelo 3D (so quads, material derivado do
yuka1, textura do conjunto 52 do ginasio de Celadon), as alturas (uma placa plana) e a colisao (andavel = 0x0600, como o
interior original; bloqueado = 0x8000; tapete = 0x0065, o da saida sul).
Coordenadas em tiles da matriz (x 0..20, z 0..45); a celula 0 cobre z 0..31 e a 1, z 32..63. O desenho passa dos limites do
bloco (nada e desenhado fora das paredes: la e preto, como nos interiores oficiais).
Paredes laterais: base baixa de tijolo com faixa de vidro no topo; parede norte: base, vidracas iguais e viga.
Uso como modulo: bloco(original_bytes, z0, abertas, arquivo) -> bytes do bloco. Linha de comando: interior_grade.py [ARQUIVO]
mostra a colisao de cada estado."""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nsbmd, bdhc
from land_data import Land

T = 1024
F = 900 / 1024                     # altura do piso no modelo (o BDHC usa 1,0)
BASE = F + 0.6                     # topo da base de tijolo; acima, o vidro inclinado para fora (estufa)
GLASS_TOP = BASE + 3.2             # topo do vidro da parede norte; acima, a viga
TOP = GLASS_TOP + 0.5
LEAN = 0.0                         # inclinacao do vidro da parede norte (tiles; 0 = vertical)
G = F - 0.45                       # base do muro baixo do sul e dos pilares de canto (o resto e preto, como nos interiores oficiais)
DEPTH = 0.8                        # profundidade da vala
WATER = F - 0.12
BED = 0.55
LIVRE, BLOQ, SAIDA = 0x0600, 0x8000, 0x0065
GRADE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../hollowtide_ds/patches/content/estufa_nevard.txt")

# materiais: nome -> (textura, paleta); todos partem do yuka1 (sem luz, so cor de vertice), como em comportas.py
MATS = {"piso": ("t_j_yuka1", "t_j_yuka1_pl"), "tabua": ("t_j_kadan1", "ht_madeira"), "pedra": ("t_j_slope", "ht_tijolo"),
        "vidro": ("t_j_karten", "ht_vidro"), "relva": ("t_j_oku1", "t_j_oku1_pl"), "planta": ("t_j_ueki", "t_j_ueki_pl"),
        "seco": ("t_j_ueki", "ht_ueki_seco"), "flor": ("t_j_hana2", "t_j_hana2_pl"), "tapete": ("t_j_yuka1", "ht_tapete"), "moldura": ("t_j_yuka1", "ht_moldura"), "terra": ("t_j_yuka1", "ht_terra"), "lirio": ("t_j_hana3", "t_j_hana3_pl"),
        "agua": ("pond_on", "pond_on"), "leito": ("pond_on", "ht_canal_seco"), "ouro": ("t_j_mark", "t_j_mark_pl"),
        "preto": ("h_kage", "h_kage_pl")}


def cor(s):                        # cinza de 0 a 31 (sombreamento por direcao da face)
    return s | (s << 5) | (s << 10)


TOPO, SUL, LESTE, NORTE = cor(31), cor(27), cor(23), cor(20)
VERMELHO = 31 | (11 << 5) | (11 << 10)


def carregar(path=GRADE):
    rows = [l.rstrip("\n") for l in open(path) if l.strip() and not l.startswith("//")]
    assert all(len(r) == len(rows[0]) for r in rows), "grade com linhas de tamanhos diferentes"
    return rows


def faixas(rows, letra):
    """Faixas contiguas de linhas que contem a letra: [(r0, r1)] de sul para norte."""
    rs = sorted({z for z, r in enumerate(rows) if letra in r}, reverse=True)
    out = []
    for z in rs:
        if out and z == out[-1][0] - 1: out[-1][0] = z
        else: out.append([z, z])
    return [(a, b) for a, b in out]


class Cena:
    def __init__(self, rows, abertas):
        self.rows, self.abertas = rows, set(abertas)
        self.W, self.H = len(rows[0]), len(rows)
        self.canais = faixas(rows, "C")                      # (r0, r1) de sul para norte
        self.rodas = sorted([(x, z) for z, r in enumerate(rows) for x, c in enumerate(r) if c == "W"], key=lambda p: -p[1])
        self.gate_canal = {g + 1: c for g, c in enumerate(self.canais)}

    def gate_da_linha_canteiro(self, z):
        """Canteiro na linha z: a comporta do canal imediatamente ao norte; sem canal ao norte, a ultima."""
        ao_norte = [g for g, (r0, r1) in self.gate_canal.items() if r1 < z]
        return min(ao_norte, key=lambda g: z - self.gate_canal[g][1]) if ao_norte else len(self.gate_canal)

    def aberta(self, g): return g in self.abertas

    def tile(self, x, z):
        return self.rows[z][x] if 0 <= z < self.H and 0 <= x < self.W else "#"

    def perm(self, x, z):
        c = self.tile(x, z)
        if c in ".PJTMNE": return SAIDA if c == "E" else LIVRE
        if c == "D":
            g = next(g for g, (r0, r1) in self.gate_canal.items() if r0 <= z <= r1)
            return LIVRE if self.aberta(g) else BLOQ
        return BLOQ


class Bloco:
    """Quads de uma celula (z em [zlo, zhi)), por material. Coordenadas globais em tiles. A celula 0 aceita z < 0 e a 1
    aceita z > 64."""

    def __init__(self, zlo):
        self.zlo, self.zhi = zlo, zlo + 32
        self.zl = -14 if zlo == 0 else zlo
        self.zh = 80 if zlo + 32 >= 64 else zlo + 32
        self.q = {}

    def add(self, mat, pts, uv, want, col):
        a, b, c = pts[0], pts[1], pts[2]
        u = (b[0] - a[0], b[1] - a[1], b[2] - a[2]); v = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
        n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        if n[0] * want[0] + n[1] * want[1] + n[2] * want[2] < 0:
            pts, uv = pts[::-1], uv[::-1]
        self.q.setdefault(mat, []).append((pts, uv, col))

    def dentro(self, za, zb): return self.zl - 1e-9 <= za and zb <= self.zh + 1e-9

    @staticmethod
    def partes(a, b, m=8):
        """Divide [a, b] em pedacos de ate m, com os cortes em multiplos de m (alinhados ao mundo: as duas celulas cortam
        o mesmo chao nos mesmos pontos, sem frestas na divisa)."""
        import math
        cortes = [a] + [k * m for k in range(math.floor(a / m) + 1, math.ceil(b / m)) if a + 1e-9 < k * m < b - 1e-9] + [b]
        return list(zip(cortes, cortes[1:]))

    @staticmethod
    def uv(mat, corners, uvk, vsinal):
        if mat == "pedra": uvk = 0.7                        # tijolos de cerca de 0,7 x 0,35 tile
        return [(a * uvk, vsinal * b * uvk) for a, b in corners]

    def h(self, mat, x0, z0, x1, z1, y, col=TOPO, uvk=1.0, up=True):          # horizontal
        z0, z1 = max(z0, self.zl), min(z1, self.zh)
        if x0 >= x1 or z0 >= z1: return
        for xa, xb in self.partes(x0, x1):
            for za, zb in self.partes(z0, z1):
                self.add(mat, [(xa, y, za), (xb, y, za), (xb, y, zb), (xa, y, zb)],
                         self.uv(mat, [(xa, za), (xb, za), (xb, zb), (xa, zb)], uvk, 1), (0, 1 if up else -1, 0), col)

    def wz(self, mat, x0, x1, z, y0, y1, face=1, col=None, uvk=1.0):           # parede de z fixo; face +1 = sul
        if face < 0 or not (self.zl <= z < self.zh) or x0 >= x1 or y0 >= y1: return   # faces para o norte nao aparecem
        col = col if col is not None else SUL
        for xa, xb in self.partes(x0, x1):
            for ya, yb in self.partes(y0, y1):
                self.add(mat, [(xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z)],
                         self.uv(mat, [(xa, ya), (xb, ya), (xb, yb), (xa, yb)], uvk, -1), (0, 0, face), col)

    def wx(self, mat, z0, z1, x, y0, y1, face=1, col=LESTE, uvk=1.0):          # parede de x fixo; face +1 = leste
        z0, z1 = max(z0, self.zl), min(z1, self.zh)
        if z0 >= z1 or y0 >= y1: return
        for za, zb in self.partes(z0, z1):
            for ya, yb in self.partes(y0, y1):
                self.add(mat, [(x, ya, za), (x, ya, zb), (x, yb, zb), (x, yb, za)],
                         self.uv(mat, [(za, ya), (zb, ya), (zb, yb), (za, yb)], uvk, -1), (face, 0, 0), col)

    def caixa(self, mat, x0, z0, x1, z1, y0, y1, topo=None, uvk=1.0, col=None):
        self.h(topo or mat, x0, z0, x1, z1, y1, col if col is not None else TOPO, uvk)
        self.wz(mat, x0, x1, z1, y0, y1, 1, col if col is not None else SUL, uvk)
        self.wx(mat, z0, z1, x1, y0, y1, 1, col if col is not None else LESTE, uvk)
        self.wx(mat, z0, z1, x0, y0, y1, -1, col if col is not None else LESTE, uvk)

    def chao_obj(self, mat, cx, cz, tam, y, col=TOPO, rect=None):
        """Quad plano de uma parte (rect em pixels do atlas, 16 px = 1 unidade de textura) centrado em (cx, cz); entra na celula do
        centro. tam = largura em tiles; a altura segue a proporcao do recorte."""
        if not (self.zl <= cz < self.zh): return
        x0, y0, x1, y1 = rect or (0, 0, 32, 32)
        w = tam; d = tam * (y1 - y0) / (x1 - x0)
        u0, u1, v0, v1 = (x0 + 0.4) / 16, (x1 - 0.4) / 16, (y0 + 0.4) / 16, (y1 - 0.4) / 16
        self.add(mat, [(cx - w / 2, y, cz - d / 2), (cx + w / 2, y, cz - d / 2), (cx + w / 2, y, cz + d / 2), (cx - w / 2, y, cz + d / 2)],
                 [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], (0, 1, 0), col)

    def hc(self, mat, x0, z0, x1, z1, y, col, uv):
        """Plano horizontal de cor chapada (todos os vertices no mesmo ponto do atlas), em partes alinhadas ao mundo."""
        z0, z1 = max(z0, self.zl), min(z1, self.zh)
        if x0 >= x1 or z0 >= z1: return
        for xa, xb in self.partes(x0, x1):
            for za, zb in self.partes(z0, z1):
                self.add(mat, [(xa, y, za), (xb, y, za), (xb, y, zb), (xa, y, zb)], [uv] * 4, (0, 1, 0), col)

    def vert_obj(self, mat, cx, z, w, h, y, col=TOPO):
        if not (self.zl <= z < self.zh): return
        self.add(mat, [(cx - w / 2, y, z), (cx + w / 2, y, z), (cx + w / 2, y + h, z), (cx - w / 2, y + h, z)],
                 [(0, 2), (2, 2), (2, 0), (0, 0)], (0, 0, 1), col)

    def roda(self, wx_, wz_, aberta):
        """Roda de comporta, de madeira, com aro fino de 16 lados (luz e sombra por angulo), 4 raios e cubo de metal, inclinada
        35 graus para a camera. Aberta ou fechada: raios em x ou em +, e uma luzinha no cubo e no pedestal (verde / vermelha);
        a roda em si nao muda de cor."""
        import math
        lado = 0.25 if wx_ < 10 else -0.25
        cx, cy, R, r = wx_ + 0.5 + lado, F + 2.75, 0.65, 0.46
        zp = wz_ + 0.2
        if not (self.zl <= zp < self.zh): return
        sn, cs = math.sin(math.radians(35)), math.cos(math.radians(35))
        def P(u, v, d=0.0):
            return (cx + u, cy + v * cs + sn * d, zp - v * sn + cs * d)
        self.caixa("pedra", wx_ + 0.1, wz_ + 0.1, wx_ + 0.9, wz_ + 0.9, F, F + 0.85)
        self.caixa("pedra", wx_ + 0.4, wz_ + 0.02, wx_ + 0.6, wz_ + 0.2, F + 0.85, cy + 0.1)      # coluna e braco do eixo
        x0, x1 = sorted((wx_ + 0.5, cx + 0.1))
        self.caixa("pedra", x0, wz_ + 0.02, x1, wz_ + 0.2, cy - 0.1, cy + 0.1)
        tinta = (14 | (31 << 5) | (14 << 10)) if aberta else (31 | (12 << 5) | (12 << 10))
        N, dep = 16, 0.12
        ang = [k * 2 * math.pi / N for k in range(N)]
        luz = lambda a: 0.5 + 0.5 * math.cos(a - math.radians(125))                # claro em cima e a esquerda
        def c(a, base):                                                              # madeira e metal laranja-marrom: claro em cima, escuro embaixo
            k = base / 31 * (0.5 + 0.5 * luz(a))
            return min(31, int(31 * k)) | (min(31, int(23 * k)) << 5) | (min(31, int(12 * k)) << 10)
        for k in range(N):
            a0, a1, am = ang[k], ang[(k + 1) % N], (ang[k] + ang[(k + 1) % N]) / 2 if k < N - 1 else ang[k] + math.pi / N
            at = lambda ra, a, d=0.0: P(ra * math.cos(a), ra * math.sin(a), d)
            self.add("tabua", [at(R, a0), at(R, a1), at(r, a1), at(r, a0)], [(0.3, 0.3)] * 4, (0, sn, cs), c(am, 31))      # face do aro
            self.add("tabua", [at(R, a0, -dep), at(R, a1, -dep), at(R, a1), at(R, a0)], [(0.3, 0.3)] * 4,
                     (math.cos(am), math.sin(am) * cs, -math.sin(am) * sn), c(am, 31))                                   # borda de fora
            self.add("tabua", [at(r, a0), at(r, a1), at(r, a1, -dep), at(r, a0, -dep)], [(0.3, 0.3)] * 4,
                     (-math.cos(am), -math.sin(am) * cs, math.sin(am) * sn), c(am + math.pi, 16))                         # borda de dentro
        giro = math.pi / 4 if aberta else 0.0
        for k in range(2):                                    # duas barras = quatro raios
            t = giro + k * math.pi / 2
            dx, dy, w = math.cos(t) * (r + 0.02), math.sin(t) * (r + 0.02), 0.06
            nx, ny = -math.sin(t) * w, math.cos(t) * w
            self.add("tabua", [P(-dx - nx, -dy - ny, 0.02), P(dx - nx, dy - ny, 0.02), P(dx + nx, dy + ny, 0.02), P(-dx + nx, -dy + ny, 0.02)],
                     [(0.3, 0.3)] * 4, (0, sn, cs), 31 | (26 << 5) | (16 << 10))
        for hub, col in ((0.2, 31 | (26 << 5) | (14 << 10)), (0.13, tinta)):                              # cubo de metal e luz
            pts = [P(hub * math.cos(a), hub * math.sin(a), 0.04 + (0.02 if col == tinta else 0)) for a in ang]
            for tri in ((0, 1, 2, 3), (0, 3, 4, 5), (0, 5, 6, 7), (0, 7, 8, 9), (0, 9, 10, 11), (0, 11, 12, 13), (0, 13, 14, 15)):
                q = [pts[i] for i in tri]
                if len(set(tri)) == 4: self.add("ouro", q, [(0.5, 0.5)] * 4, (0, sn, cs), col)
        # luz no pedestal: vermelha fechada, verde aberta
        self.caixa("pedra", wx_ + 0.2, wz_ + 0.5, wx_ + 0.8, wz_ + 0.9, F + 0.85, F + 1.05, None, 1.0, tinta)

    def dl(self, mat):
        p16 = lambda a, b: (a & 0xFFFF) | ((b & 0xFFFF) << 16)
        cmds, last = [(0x40, [1])], None
        for pts, uv, col in self.q[mat]:
            for (x, y, z), (u, v) in zip(pts, uv):
                cmds.append((0x22, [p16(int(round(u * 256)), int(round(v * 256)))]))
                if col != last:
                    cmds.append((0x20, [col])); last = col
                cmds.append((0x23, [p16(int(round((x - 16) * T)), int(round(y * T))), int(round((z - 16 - self.zlo) * T)) & 0xFFFF]))
        cmds.append((0x41, []))
        return nsbmd.encode_dl(cmds)


def hash2(a, b, c=0): return ((a * 73856093) ^ (b * 19349663) ^ (c * 83492791)) & 0xFFFF


def desenhar(c, b):
    W, H = c.W, c.H
    xi0, xi1 = 1, W - 1                       # piso: x de 1 a W-1
    CLARO, ESCURO = cor(29), cor(19)
    # --- piso e nave central (tapete vermelho na saida)
    def mat_piso(x, z):
        ch = c.tile(x, z)
        if ch == "P": return ("tabua", CLARO)
        if 9 <= x <= 11 and 4 <= z <= H - 3: return ("tabua", CLARO)
        return ("piso", TOPO)
    for z in range(H):
        x = xi0
        while x < xi1:
            if c.tile(x, z) not in ".JTMNEP": x += 1; continue
            m = mat_piso(x, z); x2 = x + 1
            while x2 < xi1 and c.tile(x2, z) in ".JTMNEP" and x2 - x < 8 and mat_piso(x2, z) == m: x2 += 1
            b.h(m[0], x, z, x2, z + 1, F, m[1])
            x = x2
    # --- canais
    for g, (r0, r1) in c.gate_canal.items():
        z0, z1 = r0, r1 + 1
        aberta = c.aberta(g)
        if aberta:
            b.h("agua", xi0, z0, xi1, z1, WATER, TOPO, 0.5)
        else:
            b.h("leito", xi0, z0, xi1, z1, F - DEPTH, 17 | (13 << 5) | (9 << 10), 0.5)
        b.wz("pedra", xi0, xi1, z0, F - DEPTH, F, 1, SUL)                     # barranco norte (o que a camera ve)
        b.h("pedra", xi0, z0 - 0.3, xi1, z0, F + 0.02, TOPO)                  # bordas de pedra no piso, de parede a parede
        b.h("pedra", xi0, z1, xi1, z1 + 0.3, F + 0.02, TOPO)
        bx0, bx1 = 9, 12
        if aberta:
            b.h("tabua", bx0, z0 - 0.3, bx1, z1 + 0.3, F + 0.03, ESCURO, 1.0)
            b.wx("tabua", z0, z1, bx0, WATER, F + 0.03, -1, LESTE)
            b.wx("tabua", z0, z1, bx1, WATER, F + 0.03, 1, LESTE)
            for xr in (bx0, bx1 - 0.14):                                          # corrimaos
                b.caixa("tabua", xr, z0 - 0.3, xr + 0.14, z1 + 0.3, F + 0.03, F + 0.42, None, 1.0)
        else:                                                                      # passarela recolhida, em pe
            b.wz("tabua", bx0, bx1, z0 + 0.02, F, F + 1.15, 1, SUL, 1.0)
            b.h("tabua", bx0, z0, bx1, z0 + 0.12, F + 1.15, ESCURO, 1.0)
            for xp in (bx0 - 0.3, bx1):
                b.caixa("tabua", xp, z0 - 0.05, xp + 0.3, z0 + 0.3, F - DEPTH, F + 1.45, None, 1.0)
    # --- canteiros 6x6
    vistos = set()
    for z in range(H):
        for x in range(W):
            if c.tile(x, z) != "B" or (x, z) in vistos: continue
            x1 = x
            while c.tile(x1 + 1, z) == "B": x1 += 1
            z1 = z
            while c.tile(x, z1 + 1) == "B": z1 += 1
            for xx in range(x, x1 + 1):
                for zz in range(z, z1 + 1): vistos.add((xx, zz))
            verde = c.aberta(c.gate_da_linha_canteiro(z))
            X0, X1, Z0, Z1 = x, x1 + 1, z, z1 + 1
            r, ytop = 0.3, F + BED
            ys = ytop - 0.1
            b.wz("tabua", X0, X1, Z1, F, ytop, 1, SUL, 1.0)
            b.wx("tabua", Z0, Z1, X1, F, ytop, 1, LESTE, 1.0)
            b.wx("tabua", Z0, Z1, X0, F, ytop, -1, LESTE, 1.0)
            b.h("tabua", X0, Z0, X1, Z0 + r, ytop, CLARO, 1.0)                      # aro de madeira, em 4 pecas sem fresta
            b.h("tabua", X0, Z1 - r, X1, Z1, ytop, CLARO, 1.0)
            b.h("tabua", X0, Z0 + r, X0 + r, Z1 - r, ytop, CLARO, 1.0)
            b.h("tabua", X1 - r, Z0 + r, X1, Z1 - r, ytop, CLARO, 1.0)
            b.wz("tabua", X0 + r, X1 - r, Z0 + r, ys, ytop, 1, SUL, 1.0)
            b.wx("tabua", Z0 + r, Z1 - r, X0 + r, ys, ytop, 1, LESTE, 1.0)
            b.wx("tabua", Z0 + r, Z1 - r, X1 - r, ys, ytop, -1, LESTE, 1.0)
            if verde:                                                              # grama de Celadon (oku1) sob arbustos e flores oficiais
                b.hc("relva", X0 + r, Z0 + r, X1 - r, Z1 - r, ys, cor(21), (0.3, 0.5))
            else:                                                                  # terra nua (piso do ginasio, escurecido)
                b.h("terra", X0 + r, Z0 + r, X1 - r, Z1 - r, ys, TOPO, 1.0)
            nx, nz = round((X1 - X0 - 2 * r) / 1.35), round((Z1 - Z0 - 2 * r) / 1.35)
            px, pz = (X1 - X0 - 2 * r) / nx, (Z1 - Z0 - 2 * r) / nz
            for i in range(nx):
                for j in range(nz):
                    cx, cz = X0 + r + px * (i + 0.5), Z0 + r + pz * (j + 0.5)
                    h = hash2(int(cx * 7), int(cz * 7), 3)
                    if verde:
                        b.chao_obj("planta", cx, cz + 0.08, 1.2, ys + 0.1, cor(30), (0, 7, 18, 21))                   # arbusto
                        if (i + j) % 2 == 0:
                            b.chao_obj("planta", cx + 0.32, cz - 0.12, 0.6, ys + 0.2, TOPO, (21, 1, 31, 11) if h % 2 else (21, 12, 31, 22))
                    elif (i + j) % 2 == 1:                                                 # um ou outro tufo seco
                        b.chao_obj("seco", cx + (h % 5 - 2) * 0.06, cz + (h // 5 % 5 - 2) * 0.06, 0.55, ys + 0.1, TOPO, (17, 23, 25, 32))
    # --- palco: bordas
    ps = [(x, z) for z, row in enumerate(c.rows) for x, ch in enumerate(row) if ch == "P"]
    if ps:
        px0, px1 = min(p[0] for p in ps), max(p[0] for p in ps) + 1
        pz0, pz1 = min(p[1] for p in ps), max(p[1] for p in ps) + 1
        b.h("pedra", px0, pz1 - 0.25, px1, pz1, F + 0.02, TOPO)
        b.h("pedra", px0, pz0, px0 + 0.25, pz1 - 0.25, F + 0.02, TOPO)
        b.h("pedra", px1 - 0.25, pz0, px1, pz1 - 0.25, F + 0.02, TOPO)
    # --- rodas (de sul para norte: comportas 1, 2, 3)
    for i, (wx_, wz_) in enumerate(c.rodas):
        b.roda(wx_, wz_, c.aberta(i + 1))
    # --- paredes laterais: base de tijolo (desce ate o leito nos canais) com faixa de vidro no topo
    def base_z(z):
        return F - DEPTH if any(r0 <= z <= r1 for r0, r1 in c.canais) else F
    Hs = H - 1.0                                              # fim sul das paredes laterais: o pilar de canto fecha de Hs a H
    NP = 14                                                                           # vidracas iguais entre 1 e Hs
    pil = [1.0 + (Hs - 1.0) * k / NP for k in range(1, NP)]                           # montantes (centros)
    for sx, x_in in ((-1, 1.0), (1, W - 1.0)):
        z = 1
        while z < Hs:
            y0 = base_z(z); z2 = z
            while z2 + 1 < Hs and base_z(z2 + 1) == y0: z2 += 1
            b.wx("pedra", z, z2 + 1, x_in, y0, BASE, -sx, LESTE)
            z = z2 + 1
        # topo da parede lateral: faixa de vidro clara entre montantes de tijolo (a camera quase de cima ve o vidro de cima, igual
        # nos dois lados e em todo o comprimento)
        xlo, xhi = min(x_in, x_in + sx * 0.5), max(x_in, x_in + sx * 0.5)
        ys_ = BASE + 0.03
        bordas = [1.0] + [v for p in pil for v in (p - 0.15, p + 0.15)] + [float(Hs)]
        for k in range(0, len(bordas), 2):
            a, bb = bordas[k], bordas[k + 1]
            for ca, cb in zip([a] + ([32.0] if a < 32 < bb else []), ([32.0] if a < 32 < bb else []) + [bb]):
                if not b.dentro(ca, cb): continue
                u0 = (ca - a) / (bb - a) * 2; u1 = (cb - a) / (bb - a) * 2
                b.add("vidro", [(xlo, ys_, ca), (xhi, ys_, ca), (xhi, ys_, cb), (xlo, ys_, cb)],
                      [(0, u0), (1, u0), (1, u1), (0, u1)], (0, 1, 0), TOPO)
        for p in pil:                                                                   # montantes de tijolo
            b.caixa("pedra", xlo, p - 0.15, xhi, p + 0.15, BASE, BASE + 0.08)
        # pilar de canto de tijolo, da altura da parede, onde terminam a faixa de vidro, a viga e o muro baixo do sul
        pxa, pxb = (0.5, 1.0) if sx < 0 else (W - 1.0, W - 0.5)
        b.caixa("pedra", pxa, Hs, pxb, H, G, BASE + 0.4)                              # pilar sul (baixo, como o muro das laterais)
        b.caixa("pedra", pxa, 0.5, pxb, 1.0, G, TOP)                                     # e o do canto norte
    # --- parede norte: base, vidro, viga
    zt = 1.0 - LEAN
    b.wz("pedra", 1, W - 1, 1, F, BASE, 1, SUL)
    b.h("pedra", 1.0, 0.5, W - 1.0, 1.0, BASE, TOPO)
    pn = [1.0 + (W - 2.0) * k / 6 for k in range(1, 6)]                              # 6 vidracas iguais, simetricas
    bordas = [1.0] + [v for p in pn for v in (p - 0.15, p + 0.15)] + [float(W - 1)]
    if b.dentro(zt, 1.0):
        for k in range(0, len(bordas), 2):
            a, bb = bordas[k], bordas[k + 1]
            ta, tb = a, bb
            b.add("vidro", [(a, BASE, 1.0), (bb, BASE, 1.0), (tb, GLASS_TOP, zt), (ta, GLASS_TOP, zt)],
                  [(0, 2), (2, 2), (2, 0), (0, 0)], (0, 0.6, 1), TOPO)
        for p in pn:
            b.add("pedra", [(p - 0.15, BASE, 1.0), (p + 0.15, BASE, 1.0), (p + 0.15, GLASS_TOP, zt), (p - 0.15, GLASS_TOP, zt)],
                  [(0, 2), (0.4, 2), (0.4, 0), (0, 0)], (0, 0.6, 1), SUL)
    b.caixa("pedra", 0.5, 0.5, W - 0.5, 1.0, GLASS_TOP, TOP)
    # lirios de vaso junto ao vidro, entre os montantes (norte)
    for k in range(6):                                                                 # um vaso no meio de cada vidraca, simetrico
        b.vert_obj("lirio", 1.0 + (W - 2.0) * (k + 0.5) / 6, 1.3, 2.3, 2.3, F)
    # --- parapeito sul, com a porta aberta de 3 tiles
    zs = H - 1
    for xa, xb in ((0.5, 9), (12, W - 0.5)):
        b.h("pedra", xa, zs, xb, zs + 1, F + 0.2, TOPO)                           # beira baixa e fina, como nos ginasios oficiais
        b.wz("pedra", xa, xb, zs + 1, G, F + 0.2, 1, SUL)
    b.h("moldura", 9.04, zs - 0.96, 11.96, zs - 0.1, F + 0.01, TOPO)                        # moldura continua em volta dos 3 tiles de saida
    b.h("tapete", 9.2, zs - 0.8, 11.8, zs - 0.26, F + 0.08, TOPO)                           # tapete vermelho vivo
    for xj in (9, 12):
        b.wx("pedra", zs, zs + 1, xj, G, F + 0.2, 1 if xj == 9 else -1, LESTE)


def bloco(original, z0, abertas, rows=None):
    """Bloco (celula com z0 = 0 ou 32) no estado dado; original = bytes do bloco do HGSS (de onde vem o cabecalho
    e os materiais do conjunto de texturas)."""
    import comportas
    rows = rows or carregar()
    c = Cena(rows, abertas)
    b = Bloco(z0)
    desenhar(c, b)
    ld = Land(original)
    md, bd = ld.rest[:ld.sizes[2]], ld.rest[ld.sizes[2]:]
    p = nsbmd.model_parts(md)
    mats, texb, palb = p["materials"]
    mats = list(mats); texb = [list(t) for t in texb]; palb = [list(t) for t in palb]
    shapes, draws = [], []
    idx = {}
    for nome, (tex, pal) in MATS.items():
        if nome not in b.q: continue
        mats.append(("ht_" + nome, dict(mats)["yuka1"])); k = len(mats) - 1
        idx[nome] = k
        for lst, n in ((texb, tex), (palb, pal)):
            e = next((e for e in lst if e[0] == n), None)
            if e: e[1].append(k)
            else: lst.append([n, [k], 0])
    # ordem de desenho: chao e agua antes, depois o resto (os quads de cima ficam na frente por profundidade)
    for nome in ("piso", "tabua", "relva", "leito", "agua", "pedra", "vidro", "seco", "planta", "lirio", "ouro", "preto", "tapete", "moldura", "terra"):
        if nome not in b.q: continue
        shapes.append((f"polygon{len(shapes)}", 6, b.dl(nome))); draws.append((idx[nome], len(shapes) - 1))
    p["materials"] = (mats, [tuple(t) for t in texb], [tuple(t) for t in palb])
    p["mat_orders"] = (None, None, None)
    p["shapes"] = shapes; p["shape_order"] = None
    p["sbc"] = (p["sbc"][0], draws, p["sbc"][2])
    # caixa do modelo (unidades de 1/1024 de tile): a do original nao cobria a estufa inteira
    info = bytearray(p["info"])
    ymin, ymax = int((F - 0.8) * T), int((TOP + 0.3) * T)
    struct.pack_into("<6h", info, 24, -16 * T, ymin, -16 * T, 32 * T - 1, ymax - ymin, 32 * T - 1)
    p["info"] = bytes(info)
    nmd = nsbmd.build_model(p, comportas.contagens(shapes))
    heights = bdhc.build([(0, 0, 32, 32, 1.0, 1.0, None)]).pack()
    ld.perms = [c.perm(x, z0 + z) if 0 <= x < 32 else BLOQ for z in range(32) for x in range(32)]
    ld.objs = []
    ld.sizes[2], ld.sizes[3] = len(nmd), len(heights)
    ld.rest = nmd + heights
    return ld.pack()


if __name__ == "__main__":
    rows = carregar(sys.argv[1] if len(sys.argv) > 1 else GRADE)
    for ab in (set(), {1}, {1, 2}, {1, 2, 3}):
        c = Cena(rows, ab)
        print("abertas", sorted(ab))
        for z in range(c.H):
            print("".join({LIVRE: ".", BLOQ: "#", SAIDA: "E"}[c.perm(x, z)] for x in range(c.W)))
