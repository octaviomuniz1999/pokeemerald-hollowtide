#!/usr/bin/env python3
"""Gerador v2 de blocos de mapa: o setor desenhado numa grade de texto (CP-DS-03B).

Arquivo do setor (texto, revisavel no repositorio):
  [doadores]  numeros dos blocos de onde vem os materiais (mesma area), ex.: 57 59
  [tiles]     32 linhas de 32 letras:
                .  grama            =  caminho de terra     e  mato alto (encontros)    f g h  flores (3 tipos)
                c  cerca (bloqueada; trechos horizontais e verticais como os de New Bark)
                B  construcao (bloqueado; o modelo vem de [objetos])   D  porta (bloqueada com comportamento 0x69, como no HGSS)
                ~  agua (lagoa)     T  arvore (floresta)    #  bloqueado (beira de penhasco, lados de rampa)
                S  objeto (o tile fica bloqueado; o modelo vem de [objetos])
                p P  ponte de tabuas sobre a agua (andavel / bloqueada com guarda-corpo): pontes()
                v  ressalto (pulo so para o sul, 0x803B; beirada baixa desenhada na borda sul)
                R  rocha solta (pedra na areia ou no mar; bloqueada, topo e faces de rocha, 1 tile acima do chao)
                > <  caminho com seta de warp para leste (0x62) / oeste (0x63), como os tapetes das casas de portao:
                     andar na direcao da seta em cima dele dispara o warp do tile (fim de estrada que leva a um portao)
                ^ _  idem para o norte (0x64) / sul (0x65) (17/12, Storm Trail; 'v' ja e o ressalto)
                s  rua de Goldenrod (andavel)   k  calcada com peca grande em cima (bloqueada: trem, caixas)
                n u  porta de casa de portao para o sul (0x6F) / para o norte (0x6E): ver pecas_goldenrod.py
  [alturas]   32 linhas de 32 caracteres: altura do chao em tiles (0-9); r = rampa (sobe para o vizinho mais alto
              no eixo norte-sul)
  [objetos]   linhas "modelo x z [dy]" (construcoes da lista da area; x e z em tiles, podem ter fracao; altura = a do
              tile + dy)
Do desenho saem: chao por material (retangulos de ate 4x4 tiles), faces de penhasco em todo desnivel entre tiles
que nao sao rampa, margem da agua, rampas inclinadas, fileiras de arvores (como as do HGSS), alturas BDHC (placas
planas e rampas) e colisao (bloqueado, mato alto 0x02, agua 0x15, livre).
Uso como modulo: gerar(bloco, blocos, arquivo) ; linha de comando: mapa_grade.py ARQUIVO (mostra a colisao)
"""
import json, math, os, struct, sys
sys.path.insert(0, os.path.dirname(__file__))
from land_data import Land
from nsbmd import encode_dl, compose
import bdhc

T = 1024
GW = GH = 32                           # tamanho da grade carregada (um bloco = 32x32; desenho global = varios blocos)


def set_size(g):
    global GW, GH
    GH, GW = len(g["tiles"]), len(g["tiles"][0])
UP = 511 << 10
MAXQ = 4
FLOOR = {"R": "wall01_g", ".": "grass01", "=": "road01", "e": "grass01", "f": "grass01", "g": "grass01", "h": "grass01", "c": "grass01",
         "T": "grass01", "#": "grass01", "S": "grass01", "~": None, "B": "grass01", "D": "road01", "v": "grass01"}
PERM = {"k": 0x8000, "n": 0x006F, "u": 0x006E, ">": 0x0062, "<": 0x0063, "^": 0x0064, "_": 0x0065, "R": 0x8000, "T": 0x8000, "#": 0x8000, "S": 0x8000, "c": 0x8000, "B": 0x8000, "D": 0x8069, "e": 0x0002, "~": 0x0015, "v": 0x803B,
        "p": 0x0000, "P": 0x8000}
ORDER = ["grass01", "road01", "road01_r", "areia", "areia_r", "meio_fio", "egrass", "egrass_u", "egrass_v", "egrass_ro", "egrass_ri", "wall01_g", "cavehole", "wall01_d", "allpeak_p", "allpeak", "slope", "sea_un",
         "sea_on", "pond_line", "sea_line02", "bridge_c", "bridge_b", "flower01", "flower02", "flower03",
         # pecas de Goldenrod, do trem e das caixas (pecas_goldenrod.py)
         "ko_road_a", "ko_road_r1", "ko_roadline_", "ko_land_b", "h_kage_lm1", "ko_foot_ko_foot", "lambert74", "bb_ko_opass",
         "wak_h01_a", "t_aji_box01", "t_linear_body07", *(f"t_lambert{k}" for k in range(3, 15)), "fence_b", "rock01", "sea_rock", "tree01_un",
         "tree01_re", "tree01"]
# mato alto do HGSS (medido no bloco 35 e conferido nos 103 blocos oficiais com mato, 23/12): o mato fica 0,1875 tile
# acima do chao e 0,125 tile para o sul; a borda e de meio tile, FORA dos tiles de mato, com quatro pecas
EGRASS_Y, EGRASS_Z = 0.1875, 0.125
BRANCO = 0x3FFFFFFF               # no lugar da normal: cor de vertice branca (peca oficial com cor em vez de normal)


def ccw(q):
    """Mesmo sentido dos quads do HGSS (area com sinal negativa no plano x-z)."""
    a = sum(q[i][0] * q[(i + 1) % 4][2] - q[(i + 1) % 4][0] * q[i][2] for i in range(4))
    return q if a < 0 else q[::-1]


def nrm(x, y, z):
    q = lambda v: int(round(max(-1, min(0.998, v)) * 512)) & 0x3FF
    return q(x) | (q(y) << 10) | (q(z) << 20)


# margem de lagoa copiada de New Bark (bloco 0): perfis (d = distancia da borda, + para a terra; y com chao 1,0; v)
# (perfis reduzidos aos pontos que dao a forma: 3 na margem, 2 na espuma; com os 5+3 pontos de New Bark, um canal
#  longo passava de 4 mil vertices num bloco, contra 1,2-2,3 mil nos blocos do HGSS)
POND_LINE = [(-0.29, 0.52, 250), (-0.11, 0.96, 89), (0.22, 1.13, 5)]
SEA_LINE = [(-0.55, 0.40, 1024), (-0.16, 0.91, 640)]


def load(path):
    sec, out = None, {"doadores": [], "tiles": [], "alturas": [], "objetos": [], "bordas": [], "pecas": [], "tamanho": (32, 32)}
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        if line.startswith("[") and line.endswith("]"):
            sec = line[1:-1]; continue
        if not line.strip() or line.lstrip().startswith(";"):
            continue
        if sec == "tamanho":
            out["tamanho"] = tuple(int(v) for v in line.split()); continue
        if sec == "doadores":
            out["doadores"] += [int(v) for v in line.split()]
        elif sec in ("tiles", "alturas"):
            assert len(line) == out["tamanho"][0], f"{sec}: linha com {len(line)} colunas: {line!r}"
            out[sec].append(line)
        elif sec == "pecas":                             # pecas_goldenrod.py: nome e medidas
            f = line.split()
            out["pecas"].append((f[0], f[1:]))
        elif sec == "bordas":
            f = line.split()                             # x z DIR: tile andavel que nao deixa sair para DIR (N S L O)
            out["bordas"].append((int(f[0]), int(f[1]), f[2]))
        elif sec == "objetos":
            f = line.split()                             # modelo x z [dy]: x, z em tiles (podem ter fracao)
            out["objetos"].append((int(f[0]), float(f[1]), float(f[2]), float(f[3]) if len(f) > 3 else 0.0))
    assert len(out["tiles"]) == out["tamanho"][1] and len(out["alturas"]) == out["tamanho"][1], "numero de linhas da grade"
    rel = path + ".json"                                 # retangulos dos mapas (gba2grade): as divisas entre eles
    if os.path.exists(rel):
        rep = json.load(open(rel))
        out["mapas"] = {k: (r["origem"][0], r["origem"][1], r["origem"][0] + r["tam"][0], r["origem"][1] + r["tam"][1])
                        for k, r in rep.items()}
    set_size(out)
    return out


def heights(g):
    """Altura no centro de cada tile; rampas interpoladas entre os vizinhos norte e sul fora da rampa."""
    H = [[None] * GW for _ in range(GH)]
    for z in range(GH):
        for x in range(GW):
            c = g["alturas"][z][x]
            if c != "r":
                H[z][x] = float(c)
    ramps = []
    for x in range(GW):
        z = 0
        while z < GH:
            if g["alturas"][z][x] == "r":
                z0 = z
                while z < GH and g["alturas"][z][x] == "r":
                    z += 1
                hn = H[z0 - 1][x] if z0 > 0 else None
                hs = H[z][x] if z < GH else None
                for k in range(z0, z):
                    t = (k - z0 + 0.5) / (z - z0)
                    H[k][x] = hn + (hs - hn) * t
                ramps.append((x, z0, z, hn, hs))
            else:
                z += 1
    ramps, g["escadas"] = escadas(g, H, ramps)
    return H, ramps


def escadas(g, H, ramps):
    """(22/12, pedido do diretor: "subidas nao naturais, replicar exemplos oficiais") As subidas de um nivel pelo
    penhasco viram ESCADA de pedra como as do HGSS (Route 46, bloco 114; Route 30, bloco 8; Route 32, bloco 28): a escada
    ocupa so a fileira da face do penhasco (45 graus, 1 tile por nivel), com o patamar de cima plano ate a beira, e um
    meio-fio de pedra (0,5 tile, textura slope) desce de cada lado cobrindo a ponta das faces vizinhas. Antes a rampa de
    areia descia pelas 2 fileiras do corte e ficava abaixo do patamar ao lado, com lascas e vaos nos lados.
    So mudam as alturas (desenho e BDHC); a colisao e a mesma. Rampas sem desnivel de 1 nivel (planas, ou a subida
    longa do canion de Storm Ridge) ficam como estavam."""
    tiles = g["tiles"]
    grupos = []
    for r in sorted(ramps, key=lambda r: (r[1], r[2], r[3], r[4], r[0])):
        if grupos and grupos[-1][-1][1:] == r[1:] and grupos[-1][-1][0] + 1 == r[0]:
            grupos[-1].append(r)
        else:
            grupos.append([r])
    novas, esc = [], []
    for gr in grupos:
        x0, x1 = gr[0][0], gr[-1][0]
        _, z0, z1, hn, hs = gr[0]
        zc = None
        if hn is not None and hs is not None and abs(hn - hs - 1) < 1e-6 and x0 > 0 and x1 < GW - 1 and z1 < GH - 1:
            lado = lambda z: max(H[z][x0 - 1], H[z][x1 + 1])
            zc = next((z for z in range(z0, z1 + 1) if lado(z) <= hs + 1e-6), None)
            if zc is not None and (zc - z0 > 1 or lado(zc - 1) < hn - 1e-6 or
                                   any(tiles[zc][x] == "~" or H[zc + 1][x] != hs for x in range(x0, x1 + 1))):
                zc = None
        if zc is None:
            novas += gr
            continue
        for x in range(x0, x1 + 1):
            for z in range(z0, zc):
                H[z][x] = hn
            for z in range(zc + 1, z1):
                H[z][x] = hs
            H[zc][x] = (hn + hs) / 2
            novas.append((x, zc, zc + 1, hn, hs))
        esc.append((x0, x1, zc, hn, hs))
    return novas, esc


def rects(cells, maxq=None):
    """Agrupa um conjunto de tiles (x, z) em retangulos de ate MAXQ x MAXQ (guloso, linha a linha)."""
    MAXQ = maxq or globals()["MAXQ"]
    left, out = set(cells), []
    for z in range(GH):
        for x in range(GW):
            if (x, z) not in left:
                continue
            w = 1
            while w < MAXQ and (x + w, z) in left and (x + w) % 32:
                w += 1
            h = 1
            while h < MAXQ and all((x + i, z + h) in left for i in range(w)) and (z + h) % 32:
                h += 1
            for i in range(w):
                for j in range(h):
                    left.discard((x + i, z + j))
            out.append((x, z, x + w, z + h))
    return out


UV_VOLTA = 32768


def recuo_uv(cs):
    """Recuo da coordenada de textura de uma peca (23/12, a volta dos 16 bits): o TEXCOORD do DS e de 16 bits com
    sinal (1/16 de texel), e uma peca que passava de 32767 dava a volta num vertice (u 32000 -> -32512): a textura
    inteira saia espremida de tras para a frente (linha rosada na areia, listras na agua). A peca inteira e recuada por
    um multiplo de 32768 = 2048 texels, que e multiplo da repeticao de qualquer textura do DS (ate 1024 texels, 2048
    com espelho; os materiais dos mapas nao tem escala de textura): o desenho fica igual e emenda com a vizinha.
    Uma peca com mais de meia volta de largura nao cabe: quem a gera tem de dividi-la (erro aqui)."""
    a, b = min(cs), max(cs)
    if b - a >= UV_VOLTA:
        raise ValueError(f"peca larga demais para a coordenada de textura de 16 bits: {a}..{b}")
    if a >= -UV_VOLTA and b < UV_VOLTA:
        return 0
    k = int(((a + b) / 2) // UV_VOLTA)
    return k * UV_VOLTA if a - k * UV_VOLTA >= -UV_VOLTA and b - k * UV_VOLTA < UV_VOLTA else (k + 1) * UV_VOLTA


class Mesh:
    def __init__(self):
        self.quads = {}

    def quad(self, mat, verts, n=UP):
        self.quads.setdefault(mat, []).append((verts, n))

    def flat(self, mat, r, h, uv0=(0, 0)):
        x0, z0, x1, z1 = r
        u = lambda x: int(uv0[0] + 256 * (x - 16)); v = lambda z: int(uv0[1] + 256 * (z - 16))
        self.quad(mat, [(x0, h, z1, u(x0), v(z1)), (x1, h, z1, u(x1), v(z1)), (x1, h, z0, u(x1), v(z0)), (x0, h, z0, u(x0), v(z0))])

    def dl(self, mat):
        cmds, last, prev = [(0x40, [1])], None, None
        for verts, n in self.quads[mat]:
            du, dv = recuo_uv([int(round(a[3])) for a in verts]), recuo_uv([int(round(a[4])) for a in verts])
            for x, y, z, u, v in verts:
                u, v = int(round(u)) - du, int(round(v)) - dv
                cmds.append((0x22, [(u & 0xFFFF) | ((v & 0xFFFF) << 16)]))
                if n != last:
                    cmds.append((0x20, [0x7FFF]) if n == BRANCO else (0x21, [n])); last = n
                X, Y, Z = int(round((x - 16) * T)), int(round(y * T)), int(round((z - 16) * T))
                p16 = lambda a, b: (a & 0xFFFF) | ((b & 0xFFFF) << 16)
                if prev and prev[1] == Y:
                    cmds.append((0x26, [p16(X, Z)]))
                elif prev and prev[2] == Z:
                    cmds.append((0x25, [p16(X, Y)]))
                elif prev and prev[0] == X:
                    cmds.append((0x27, [p16(Y, Z)]))
                else:
                    cmds.append((0x23, [p16(X, Y), Z & 0xFFFF]))
                prev = (X, Y, Z)
        cmds.append((0x41, []))
        return encode_dl(cmds)


SETAS_CAM = "><^_nusk"            # letras desenhadas como caminho


def setas(g):
    """O desenho com as setas de warp (> < ^ _), as portas de portao, a rua e a calcada bloqueada como caminho: so a colisao
    (perms) e o pecas_goldenrod.py as distinguem."""
    t = g["tiles"]
    if not any(c in r for r in t for c in SETAS_CAM):
        return g
    conv = lambda r: "".join("=" if c in SETAS_CAM else c for c in r) if isinstance(r, str) else ["=" if c in SETAS_CAM else c for c in r]
    return dict(g, tiles=[conv(r) for r in t])


SAIA_P = 32                       # moldura virtual em volta do desenho (multiplo de 32: as divisas de bloco nao mudam)
# (29/12) a leste do mar de Tidemouth o bloco original do HGSS fica mais alto que a moldura: as copas dela furavam o chao dele.
# (x0, z0, z1): dali para leste a moldura nao leva arvore
SAIA_SEM_ARVORE = [(288, 136, 215)]
SAIA_X, SAIA_N, SAIA_S = 9, 10, 7    # quanto a camera do HGSS alcanca do tile do jogador (medido nas capturas da borda
                                      # preta, 23/12): 8,9 tiles para os lados na linha de cima da tela (14,4 px por tile;
                                      # 7 na de baixo), 6,6 para o sul; o norte (sem borda alcancavel hoje) com folga


def alcancaveis(tiles, minimo=30):
    """Tiles onde o jogador chega: os grupos andaveis grandes (4-vizinhos) e a agua ligada a eles (Surf)."""
    GH_, GW_ = len(tiles), len(tiles[0])
    bloq = set("#TBSc~RP ")
    def grupos(ok):
        visto, out = set(), []
        for z in range(GH_):
            for x in range(GW_):
                if (x, z) in visto or not ok(tiles[z][x]):
                    continue
                pilha, g_ = [(x, z)], []
                visto.add((x, z))
                while pilha:
                    a, b = pilha.pop(); g_.append((a, b))
                    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        q = (a + dx, b + dz)
                        if 0 <= q[0] < GW_ and 0 <= q[1] < GH_ and q not in visto and ok(tiles[q[1]][q[0]]):
                            visto.add(q); pilha.append(q)
                out.append(g_)
        return out
    anda = set().union(*[set(g_) for g_ in grupos(lambda c: c not in bloq) if len(g_) >= minimo])
    agua = set()
    for g_ in grupos(lambda c: c == "~"):
        if len(g_) >= 20 and any((a + dx, b + dz) in anda for a, b in g_ for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            agua |= set(g_)
    return anda | agua


MARGENS = {"pond_line", "sea_line02"}


def juntar_pecas(quads, comp_max=16, celula=None):
    """Junta pecas vizinhas do mesmo material que continuam uma a outra: B encosta numa aresta de A (mesmas posicoes e
    mesmo u/v) e e A transladado, com o mesmo passo de u/v. O desenho e o mesmo, com menos poligonos (so na moldura)."""
    ch = lambda v: tuple(round(a, 4) for a in v)
    qs, ns = [list(vs) for vs, n in quads], [n for vs, n in quads]
    vivo = [True] * len(qs)
    mudou = True
    while mudou:
        mudou = False
        idx = {}
        for k, vs in enumerate(qs):
            if vivo[k]:
                for i in range(4):
                    idx.setdefault((ns[k], frozenset((ch(vs[i]), ch(vs[(i + 1) % 4])))), []).append(k)
        for k in range(len(qs)):
            if not vivo[k]:
                continue
            vs = qs[k]
            for i in range(4):
                a0, a1, a2, a3 = vs[i], vs[(i + 1) % 4], vs[(i + 2) % 4], vs[(i + 3) % 4]
                par = None
                for k2 in idx.get((ns[k], frozenset((ch(a0), ch(a1)))), ()):
                    if k2 == k or not vivo[k2]:
                        continue
                    b = qs[k2]
                    lado = {}
                    for jj in range(4):
                        for d in (-1, 1):
                            if ch(b[jj]) in (ch(a0), ch(a1)) and ch(b[(jj + d) % 4]) not in (ch(a0), ch(a1)):
                                lado[ch(b[jj])] = b[(jj + d) % 4]
                    if len(lado) != 2:
                        continue
                    f0, f1 = lado[ch(a0)], lado[ch(a1)]
                    # B continua A na mesma direcao, com o mesmo passo de u/v por tile (r = comprimento de B / de A)
                    la = math.hypot(a0[0] - a3[0], a0[2] - a3[2]) + abs(a0[1] - a3[1])
                    lb = math.hypot(f0[0] - a0[0], f0[2] - a0[2]) + abs(f0[1] - a0[1])
                    if la < 1e-6:
                        continue
                    r = lb / la
                    if celula:                   # a peca junta nao passa de uma divisa de CELULA tiles (x e z): as
                        xs_ = [a3[0], a2[0], f0[0], f1[0]]; zs_ = [a3[2], a2[2], f0[2], f1[2]]   # faixas paralelas
                        if math.floor(min(xs_) / celula + 1e-6) != math.ceil(max(xs_) / celula - 1e-6) - 1 and \
                                max(xs_) - min(xs_) > 1e-6 or \
                                math.floor(min(zs_) / celula + 1e-6) != math.ceil(max(zs_) / celula - 1e-6) - 1 and \
                                max(zs_) - min(zs_) > 1e-6:   # se partem nos mesmos pontos (sem junta em T entre elas)
                            continue
                    if all(abs((f[t] - a[t]) - r * (a[t] - ant[t])) < 1e-3 * max(1, r) for a, ant, f in
                           ((a0, a3, f0), (a1, a2, f1)) for t in range(5)) and \
                            max(abs(f0[0] - a3[0]), abs(f0[2] - a3[2])) <= comp_max:
                        par = (k2, f0, f1)
                        break
                if par:
                    k2, f0, f1 = par
                    novo = list(vs)
                    novo[i], novo[(i + 1) % 4] = f0, f1
                    qs[k] = novo; vivo[k2] = False; mudou = True
                    break
    return [(tuple(q), n) for q, n, v in zip(qs, ns, vivo) if v]


def build_mesh_com_saia(g):
    """(23/12, testador: lasca preta no canto da tela em (279,142)) Borda externa do desenho: onde o jogador chega
    (andando ou com Surf) e a camera alcanca fora do desenho, aparecia o vazio preto (oeste, sul e leste fora da matriz)
    ou a fresta para o bloco original do HGSS em outra altura (leste, celulas da coluna 9). O desenho e gerado numa
    moldura virtual de SAIA_P tiles que continua o tile da borda (arvore, agua ou chao, na altura da borda), com as
    mesmas pecas oficiais e as mesmas regras (fileiras de arvores, margens, agua); da moldura ficam so as pecas que a
    camera alcanca de algum tile onde o jogador chega. Colisao e alturas nao mudam: a moldura nao vira tile. O que esta
    dentro do desenho sai igual (a moldura e multiplo de 32 e de 2: as divisas de bloco e o par das arvores nao mudam;
    o u/v corre com o mundo e o deslocamento de 32 tiles e multiplo da repeticao das texturas)."""
    tiles0 = setas(g)["tiles"]
    W, Hh = len(tiles0[0]), len(tiles0)
    P = SAIA_P
    alc = alcancaveis(tiles0)
    perto = [(x, z) for x, z in alc if x < SAIA_X or x >= W - SAIA_X or z < SAIA_N or z >= Hh - SAIA_S]
    mascara = set()
    for x, z in perto:
        for zz in range(max(-P, z - SAIA_N), min(Hh + P, z + SAIA_S + 1)):
            for xx in range(max(-P, x - SAIA_X), min(W + P, x + SAIA_X + 1)):
                if not (0 <= xx < W and 0 <= zz < Hh):
                    mascara.add((xx, zz))
    if not mascara:
        return build_mesh(g)
    cl = lambda a, n: min(max(a, 0), n - 1)
    def letra(c):
        return c if c in "T~" else "."
    pedra = set().union(*(tiles_da_pedra(*q) for q in PEDRAS_DO_MAR))
    tp, ap = [], []
    for z in range(-P, Hh + P):
        lt, la = [], []
        for x in range(-P, W + P):
            dentro = 0 <= x < W and 0 <= z < Hh
            c = g["tiles"][cl(z, Hh)][cl(x, W)]
            a = g["alturas"][cl(z, Hh)][cl(x, W)]
            if not dentro:
                c = ("R" if (x, z) in pedra else "~") if c == "R" else letra(c)
                assert a != "r", f"rampa na borda do desenho ({cl(x, W)}, {cl(z, Hh)})"
            lt.append(c); la.append(a)
        tp.append("".join(lt)); ap.append("".join(la))
    gp = dict(g, tiles=tp, alturas=ap, tamanho=(W + 2 * P, Hh + 2 * P))
    set_size(gp)
    global _DESLOC
    _DESLOC = P
    try:
        mp, Hp, rp = build_mesh(gp)
    finally:
        set_size(g)
        _DESLOC = 0
    m = Mesh()
    for mat, quads in mp.quads.items():
        moldura, margem = {}, []
        for verts, n in quads:
            vs = [(x - P, y, z - P, u, v) for x, y, z, u, v in verts]
            cx = sum(a[0] for a in vs) / len(vs); cz = sum(a[2] for a in vs) / len(vs)
            if 0 <= cx < W and 0 <= cz < Hh:
                if mat in MARGENS:
                    margem.append((vs, n))
                else:
                    m.quad(mat, vs, n)
                continue
            if mat.startswith("tree01") and any(cx >= x0 and z0 <= cz < z1 + 1 for x0, z0, z1 in SAIA_SEM_ARVORE):
                continue
            x0, x1 = int(math.floor(min(a[0] for a in vs))), int(math.ceil(max(a[0] for a in vs)))
            z0, z1 = int(math.floor(min(a[2] for a in vs))), int(math.ceil(max(a[2] for a in vs)))
            if any((xx, zz) in mascara for xx in range(x0, max(x1, x0 + 1)) for zz in range(z0, max(z1, z0 + 1))):
                # a moldura vai para o bloco da borda (o mais perto); as pecas de um bloco se juntam entre si
                bl = (min(max(int(cx // 32), 0), (W - 1) // 32), min(max(int(cz // 32), 0), (Hh - 1) // 32))
                moldura.setdefault(bl, []).append((vs, n))
        for bl, qs in sorted(moldura.items()):
            for vs, n in juntar_pecas(qs, celula=8):
                m.quad(mat, list(vs), n)
        # margens da agua (pond_line, sea_line02): o gerador faz um pedaco por tile; os pedacos que se continuam numa
        # faixa reta viram um so, partidos nas divisas de 8 tiles (as faixas paralelas da margem se partem nos mesmos
        # pontos). Mesmo desenho, menos poligonos (o rio da Route 12 tinha 1300 pedacos de margem em 4 blocos)
        for vs, n in juntar_pecas(margem, celula=8):
            m.quad(mat, list(vs), n)
    H = [r[P:P + W] for r in Hp[P:P + Hh]]
    ramps = [(x - P, z0 - P, z1 - P, hn, hs) for x, z0, z1, hn, hs in rp if 0 <= x - P < W]
    return m, H, ramps


def mato_alto(m, tiles, H, top, ramp_cells):
    """(23/12, diretor: "patches de grama antinaturais") Mato alto como no HGSS (bloco 35; regra conferida nos 103 blocos
    oficiais com mato, onde a borda aparece em 97% das arestas, encostando em grama, caminho, arvore, pedra, muro e agua):
    - os tiles de mato: material egrass, 0,1875 tile acima do chao e deslocado 0,125 tile para o sul (a camera ve o mato
      "de pe"; a borda de baixo cai na frente do tile);
    - em volta, FORA do mato, uma borda de meio tile em pecas de um quarto de tile, escolhidas pelos vizinhos de cada
      quarto (A = vizinho do lado, B = vizinho de cima/baixo, C = diagonal):
        A e B mato -> egrass_ri (canto de dentro), quadrante da textura = o lado da quina;
        so A       -> egrass_v (lado), u 128->256 com o mato a oeste, 0->128 com o mato a leste;
        so B       -> egrass_u (cima/baixo), v 128->256 com o mato ao norte, 0->128 com o mato ao sul;
        so C       -> egrass_ro (canto de fora), quadrante da textura = o lado oposto ao do mato;
      u e v correm com o mundo (256 por tile), como no HGSS: uma faixa que atravessa a divisa de bloco nao tem emenda.
    - a peca so vai num tile do mesmo nivel do mato (num penhasco, na agua ou na rampa o mato termina reto na beira).
    Antes: so o egrass em retangulos, 0,12 acima, terminando num corte reto (a "escadinha" de quadrados)."""
    E = {(x, z) for z in range(GH) for x in range(GW) if tiles[z][x] == "e"}
    if not E:
        return
    Y, DZ = EGRASS_Y, EGRASS_Z
    for hz in sorted({H[z][x] for x, z in E}):
        for x0, z0, x1, z1 in rects({c for c in E if H[c[1]][c[0]] == hz}):
            u0, v0 = 256 * (x0 % 16), 256 * (z0 % 16)
            u1, v1 = u0 + 256 * (x1 - x0), v0 + 256 * (z1 - z0)
            m.quad("egrass", [(x0, hz + Y, z1 + DZ, u0, v1), (x1, hz + Y, z1 + DZ, u1, v1), (x1, hz + Y, z0 + DZ, u1, v0),
                              (x0, hz + Y, z0 + DZ, u0, v0)])
    retas = {}                                   # (mat, fixo...) -> pedacos de meio tile ao longo da borda
    for z in range(GH):
        for x in range(GW):
            if (x, z) in E or (x, z) in ramp_cells:
                continue
            for sx in (-1, 1):
                for sz in (-1, 1):
                    A, B, C = (x + sx, z) in E, (x, z + sz) in E, (x + sx, z + sz) in E
                    if not (A or B or C):
                        continue
                    viz = (x + sx, z) if A else ((x, z + sz) if B else (x + sx, z + sz))
                    hz = H[viz[1]][viz[0]]
                    if A and B and H[z][x + sx] != H[z + sz][x]:
                        continue
                    if abs(top(x, z) - hz) > 1e-6:
                        continue
                    xa, xb = (x, x + 0.5) if sx < 0 else (x + 0.5, x + 1)
                    za, zb = (z, z + 0.5) if sz < 0 else (z + 0.5, z + 1)
                    if A and B or not (A or B):
                        mat = "egrass_ri" if A else "egrass_ro"
                        qx, qz = (sx, sz) if A else (-sx, -sz)
                        ua, va = (0 if qx < 0 else 128), (0 if qz < 0 else 128)
                        m.quad(mat, [(xa, hz + Y, zb + DZ, ua, va + 128), (xb, hz + Y, zb + DZ, ua + 128, va + 128),
                                     (xb, hz + Y, za + DZ, ua + 128, va), (xa, hz + Y, za + DZ, ua, va)])
                    elif A:
                        ua, ub = (128, 256) if sx < 0 else (0, 128)
                        retas.setdefault(("egrass_v", xa, xb, ua, ub, hz), []).append((za, zb))
                    else:
                        va, vb = (128, 256) if sz < 0 else (0, 128)
                        retas.setdefault(("egrass_u", za, zb, va, vb, hz), []).append((xa, xb))
    for (mat, f0, f1, t0, t1, hz), pecas in retas.items():
        pecas.sort()
        runs = []
        for a, b in pecas:                       # pedacos seguidos viram uma faixa (ate 4 tiles, sem cruzar divisa)
            if runs and abs(runs[-1][1] - a) < 1e-6 and b - runs[-1][0] <= 4 and int(a) % 32 + (a % 1) != 0:
                runs[-1][1] = b
            else:
                runs.append([a, b])
        for a, b in runs:
            c0 = 256 * (a - math.floor(a))       # o v/u corre com o mundo: 256 por tile, fase do tile
            c1 = c0 + 256 * (b - a)
            if mat == "egrass_v":                # f = x do lado, t = u; corre em z
                q = [(f0, hz + Y, b + DZ, t0, c1), (f1, hz + Y, b + DZ, t1, c1), (f1, hz + Y, a + DZ, t1, c0), (f0, hz + Y, a + DZ, t0, c0)]
            else:                                # f = z do lado, t = v; corre em x
                q = [(a, hz + Y, f1 + DZ, c0, t1), (b, hz + Y, f1 + DZ, c1, t1), (b, hz + Y, f0 + DZ, c1, t0), (a, hz + Y, f0 + DZ, c0, t0)]
            m.quad(mat, q)


# (25/12, testador e diretor) Pedras do mar postas a mao no arranjo (x, z, tamanho; tamanho 2 = pedra de 2x2 tiles), coladas na
# costa: quem surfava ao norte da casa de portao da Passway sumia atras do telhado, em (238-241,197-199), e em (239-241,196) so se
# via a cabeca. O gba2grade.py poe 'R' nos tiles que elas ocupam. As de (238-241,197-199) ficam quase todas atras do telhado
PEDRAS_DO_MAR = [(240, 195, 2), (238, 196, 2), (237, 197, 1), (236, 198, 2), (238, 198, 2), (240, 197, 2), (240, 199, 1), (241, 199, 1),
                 (242, 198, 1), (242, 199, 1), (243, 199, 1),
                 # (28/12) e atras do telhado da casa de portao leste (0xF7), em (258-262,215), e na junta do cabo da prainha, (221,201)
                 (221, 201, 1), (258, 215, 1), (259, 214, 2), (261, 215, 1), (262, 214, 2),
                 # (29/12) os rios da Route 4 e de Tradepost paravam sozinhos na ultima linha do mundo: fileira de pedras grandes,
                 # como o HeartGold fecha os dele. Metade delas cai na moldura
                 (41, 511, 2), (43, 511, 2), (45, 511, 2), (92, 511, 2), (94, 511, 2)]


BARRANCO_FORA = [(214, 202, 222, 218)]     # (x0, z0, x1, z1) fora dos mapas com o barranco oficial: a prainha da Passway (gba2grade.PRAINHA)

# (29/12, diretor: "sim") o barranco oficial em toda a ilha da Liga, com as paredes que descem ao sul da saida do tunel. So o desenho: a
# Liga fica fora de BEIRA_OFICIAL, que tambem mexe em tiles. Vale ainda no pe dos pilares ('B') e na grama lacrada ('.')
BARRANCO_LIGA = [(46, 298, 76, 341)]
# (30/12, diretor: "pode sim") Horizon: nas celulas de Celadon o caminho (road01) sai de tijolo. Nestes tiles (x0, z0, x1, z1) sai de
# areia, a mesma da rota ("areia" e "areia_r" no land.json): da entrada norte ate a porta do Star Pavilion
CAMINHO_DE_AREIA = [(227, 288, 237, 296)]
# onde o tijolo continua, o meio-fio oficial de Celadon (tama_br, blocos 170 a 172) na emenda: (x0, x1, z), sobre o tijolo
MEIO_FIO = [(230, 231, 297), (236, 237, 297)]
# (29/12) fora dessas duas, onde o barranco acaba no alto de outro mais baixo e a ponta ficava aberta (furo preto na Route 2, visto de
# (100,170)): leva as mesmas tampas
BARRANCO_TAMPA = [(92, 174, 98, 178)]
# (29/12) agua (x, z) sem espuma na beira do lado: na Route 11 so as duas linhas da mata rebaixada ficam na altura da agua, e a risca comecava
# e acabava no meio da costa. O resto dela, mais alto, nao tem espuma
SEM_MARGEM = {(175, 144), (175, 145)}
# (29/12, testador) a peca ocupa o tile inteiro e tapava o batente da casa do tunel (kn_chika, fachada em x 61,12-64,88): ao lado dela
# a parede recua uma coluna ate o fim, so no desenho (colisao e alturas nao mudam). O tile que sobra ao pe dela, ao sul da casa, leva pedra
# e arbustos (gba2grade.PE_DO_PAREDAO), para o bloqueio ter causa a vista. (x0, z0, x1, z1), nivel
RECUO_DO_BARRANCO = [((60, 326, 61, 341), 1)]

# (28/12) onde a mata rebaixada da Passway encosta na do nivel de cima: a arvore de 2x2 nao atravessa o degrau (ficava toda no
# nivel de baixo, com uma fresta de grama nua em x = 222 e em x = 214)
QUEBRA_DE_MATA = {(221, z) for z in range(216, 222)} | {(213, z) for z in range(224, 235)}
# (28/12, testador) beira norte das matas na altura da agua: a arvore de 2x2 encostada na beira cobria quem anda (areia da prainha,
# z 217) ou surfa logo ao norte (so o bone a vista). (x0, z, x1): as linhas z e z+1 saem em arbustos de 1 tile e a mata grande comeca
# duas linhas atras. So o desenho muda: os tiles continuam mata, bloqueados
BEIRA_DE_ARBUSTO = [(214, 218, 221), (193, 216, 213), (218, 202, 221), (108, 244, 135), (98, 246, 107), (136, 246, 147), (148, 248, 151),
                    (96, 252, 97), (152, 252, 153),
                    (212, 218, 213), (222, 208, 223),      # ao lado da areia (214,217) e ao sul do corredor de cima (222-223,207)
                    # (29/12) costa norte da Route 11, mata ao sul do braco de mar de Breezeport e o degrau de (96-97,172), na Route 2
                    (176, 144, 216), (144, 176, 151), (96, 172, 97)]
QUEBRA_DE_MATA |= {(x, z) for x0, z, x1 in BEIRA_DE_ARBUSTO for x in range(x0, x1 + 1)}
QUEBRA_DE_MATA |= {(-32, z) for z in range(180, 216)}    # (29/12) mata da borda oeste: o par (-1, 0) fecha a beira com arvore grande
# e a da borda leste, em arbustos: logo depois dela ja esta o bloco original do HGSS, mais alto (SAIA_SEM_ARVORE)
QUEBRA_DE_MATA |= {(287, z) for z in range(136, 216)}
QUEBRA_DE_MATA |= {(61, z) for z in range(330, 333)}      # arbustos de PE_DO_PAREDAO: os vizinhos continuam como estavam


def tiles_da_pedra(x, z, tam):
    return {(x + i, z + j) for i in range(tam) for j in range(tam)}


def pedras(tiles):
    """(23/12, diretor: "morrinhos antinaturais") Pedra solta 'R' com a pedra redonda do HGSS: grupos de R ligados;
    o grupo cercado de agua e pedra do mar (sea_rock, o chao vira agua), o resto e pedra de terra (rock01, o chao e o
    dos vizinhos). Devolve (desenho com R trocado por '~' ou '#', [(x, z, tamanho, material)]): pedra grande (2x2) em
    toda janela 2x2 de R do grupo (podem se sobrepor, como as fileiras de pedras do mar do HGSS), pedra pequena (1 tile)
    em cada R que nenhuma grande cobre. A colisao nao muda (sai do desenho original)."""
    R = {(x, z) for z, r in enumerate(tiles) for x, c in enumerate(r) if c == "R"}
    if not R:
        return tiles, []
    t2 = [list(r) for r in tiles]
    lista, vistos = [], set()
    for p in sorted(R, key=lambda t: (t[1], t[0])):
        if p in vistos:
            continue
        grupo, pilha = {p}, [p]
        while pilha:
            x, z = pilha.pop()
            for n in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                if n in R and n not in grupo:
                    grupo.add(n); pilha.append(n)
        vistos |= grupo
        postas = [(x + _DESLOC, z + _DESLOC, t) for x, z, t in PEDRAS_DO_MAR if (x + _DESLOC, z + _DESLOC) in grupo]
        if postas:
            assert set().union(*(tiles_da_pedra(*q) for q in postas)) == grupo, ("PEDRAS_DO_MAR", sorted(grupo))
            lista += [(*q, "sea_rock") for q in postas]
            for x, z in grupo:
                t2[z][x] = "~"
            continue
        viz = [tiles[z + dz][x + dx] for x, z in grupo for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))
               if 0 <= z + dz < len(tiles) and 0 <= x + dx < len(tiles[0]) and (x + dx, z + dz) not in grupo]
        mar = bool(viz) and all(c == "~" for c in viz)
        mat = "sea_rock" if mar else "rock01"
        cob = set()
        for x, z in sorted(grupo, key=lambda t: (t[1], t[0])):
            if all((x + i, z + j) in grupo for i in (0, 1) for j in (0, 1)):
                lista.append((x, z, 2, mat)); cob |= {(x + i, z + j) for i in (0, 1) for j in (0, 1)}
        for x, z in sorted(grupo - cob, key=lambda t: (t[1], t[0])):
            lista.append((x, z, 1, mat))
        for x, z in grupo:
            t2[z][x] = "~" if mar else "#"
    return ["".join(r) for r in t2], lista


# (23/12, testador: "risca cinza solta na areia" em Tidemouth (269-277,173)) O HGSS so desenha grama com 2 tiles ou
# mais de largura entre dois caminhos; a borda road01_r (1 tile, no lado da grama) de uma grama de 1 tile cobria-a
# inteira dos dois lados e sobrava so a linha escura do meio. Nenhuma grama de 1 tile chega ao desenho (so o desenho
# muda; colisao, marcas e alturas saem do mapa original, e grama e caminho sao iguais ao andar):
# - topo de lampiao: o '=' em cima de um 'S' sem caminho dos lados e o metatile de cima do lampiao do GBA (0x362, em
#   cima da grama); quando ele cria grama de 1 tile ao lado, vira grama no desenho;
# - ALARGAR: faixas longas que organizam o lugar ficam com 2 tiles (a fileira de caminho ao lado vira grama no
#   desenho; o caminho que sobra continua com 2 tiles ou mais);
# - o resto vira caminho no desenho: grama vira '=' e tile bloqueado (lampiao, casa, cerca, arvore, mureta) fica com
#   chao de caminho, como as cercas ko_fence_a da HeartGold em cima da calcada de Goldenrod.
GRAMA_ESTREITA = []              # o que grama_estreita mudou no ultimo desenho (lista para conferencia)
_DESLOC = 0                      # build_mesh_com_saia desenha numa moldura: as coordenadas da grade andam SAIA_P
# (25/12) chao de caminho sob bloqueados sem vizinho andavel: a fileira fechada entre a cerca e o trem de Ferralia virava uma
# faixa de grama no meio da calcada. (x0, z0, x1, z1) no desenho
PISO_CAMINHO = [(229, 479, 239, 479)]
ALARGAR = [
    (269, 174, 277, 174),        # Tidemouth: a faixa (269-277,173) desce para 173-174; o caminho de baixo fica com 3
]


def grama_estreita(tiles, alt, piso_bloq):
    """Devolve (desenho, chao de caminho forcado, lista do que mudou) sem grama de 1 tile entre dois caminhos."""
    W_, H_ = len(tiles[0]), len(tiles)
    t2 = [list(r) for r in tiles]
    forca = set()
    mudou = []
    mole = set(".fghecTv#SB")

    def cam(x, z, x0, z0):
        if not (0 <= x < W_ and 0 <= z < H_) or alt[z][x] == "r" or alt[z][x] != alt[z0][x0]:
            return False
        c = t2[z][x]
        return c == "=" or (x, z) in forca or c in "BSD#" and piso_bloq.get((x, z)) == "road01"

    def estreitas():
        out = []
        for z in range(H_):
            for x in range(W_):
                c = t2[z][x]
                if c not in mole or alt[z][x] == "r" or cam(x, z, x, z):
                    continue
                if cam(x, z - 1, x, z) and cam(x, z + 1, x, z) or cam(x - 1, z, x, z) and cam(x + 1, z, x, z):
                    out.append((x, z))
        return out
    ini = estreitas()
    perto = set(ini)
    for x, z in ini:
        perto |= {(x + dx, z + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)}
    # topo de lampiao
    for z in range(H_ - 1):
        for x in range(1, W_ - 1):
            if t2[z][x] == "=" and t2[z + 1][x] == "S" and not cam(x - 1, z, x, z) and not cam(x + 1, z, x, z) and \
                    not (cam(x, z - 1, x, z) and cam(x, z + 1, x, z)) and ((x, z) in perto or (x, z + 1) in perto):
                t2[z][x] = "."
                mudou.append((x, z, "=", "grama", "topo do lampiao (S em baixo)"))
    D = _DESLOC
    for x0, z0, x1, z1 in ALARGAR:
        for z in range(z0 + D, z1 + D + 1):
            for x in range(x0 + D, x1 + D + 1):
                assert t2[z][x] == "=", f"ALARGAR: ({x - D},{z - D}) nao e caminho"
                t2[z][x] = "."
                mudou.append((x, z, "=", "grama", "faixa alargada para 2 tiles"))
    for _ in range(8):
        est = estreitas()
        if not est:
            break
        for x, z in est:
            c = t2[z][x]
            if c in "BSD#cT":
                forca.add((x, z))
                mudou.append((x, z, c, "chao de caminho", "tile com modelo entre dois caminhos"))
            elif c in ".v":
                t2[z][x] = "="
                mudou.append((x, z, c, "caminho", "grama de 1 tile entre dois caminhos"))
            else:
                raise AssertionError(f"grama de 1 tile com '{c}' em ({x},{z}): decidir em ALARGAR")
    assert not estreitas(), "sobrou grama de 1 tile"
    return ["".join(r) for r in t2], forca, [(x - D, z - D, *r) for x, z, *r in mudou]


# (23/12, diretor: divisa Route 1 -> Harvestvale) No GBA dois mapas vizinhos nunca aparecem lado a lado; no DS a
# emenda fica a mostra. Onde um caminho chega na linha da divisa e recomeca do outro lado, com so grama andavel no meio
# (ate DIVISA_VAO tiles, tudo na mesma altura), o meio vira caminho no desenho, coluna a coluna: o caminho segue com a
# largura que tem e alarga ou estreita ja dentro do mapa, com as bordas e quinas oficiais. So o desenho muda (colisao,
# marcas de mato e alturas saem do mapa original; grama e caminho sao iguais ao andar).
DIVISA_VAO = 4
DIVISAS = []                     # o que divisas() mudou no ultimo desenho (lista para conferencia)


def divisas(tiles, alt, mapas):
    W_, H_ = len(tiles[0]), len(tiles)
    t2 = [list(r) for r in tiles]
    D = _DESLOC
    mudou = []
    for a, ra in mapas.items():
        for b, rb in mapas.items():
            if a == b:
                continue
            for o in ("h", "v"):
                if o == "h" and ra[3] == rb[1]:
                    s, i0, i1 = rb[1], max(ra[0], rb[0]), min(ra[2], rb[2])
                elif o == "v" and ra[2] == rb[0]:
                    s, i0, i1 = rb[0], max(ra[1], rb[1]), min(ra[3], rb[3])
                else:
                    continue
                pos = (lambda i, d: (i + D, s + d + D)) if o == "h" else (lambda i, d: (s + d + D, i + D))
                for i in range(i0, i1):
                    def c(d):
                        x, z = pos(i, d)
                        return t2[z][x] if 0 <= x < W_ and 0 <= z < H_ else "?"
                    up = next((d for d in range(-1, -DIVISA_VAO - 2, -1) if c(d) == "="), None)
                    dn = next((d for d in range(0, DIVISA_VAO + 1) if c(d) == "="), None)
                    if up is None or dn is None or not 1 < dn - up <= DIVISA_VAO + 1:
                        continue
                    if not all(c(d) in ".fv" for d in range(up + 1, dn)):
                        continue
                    hs = {alt[pos(i, d)[1]][pos(i, d)[0]] for d in range(up, dn + 1)}
                    if len(hs) != 1 or "r" in hs:
                        continue
                    for d in range(up + 1, dn):
                        x, z = pos(i, d)
                        mudou.append((x - D, z - D, t2[z][x], "caminho", f"divisa {a}/{b}"))
                        t2[z][x] = "="
    return ["".join(r) for r in t2], mudou


# (23/12, diretor: "Pontes de madeira": sim) Ponte de tabuas do HGSS no lugar do aterro de areia sobre o rio. Pecas,
# medidas e u/v copiadas da ponte do bloco 14 (celula (25,12) da matriz 0; as mesmas pecas nos blocos 15, 27, 28 e
# 158-163): piso bridge_c 0,125 acima do chao, tabuas atravessadas (u na largura, v 16 texels por tile ao longo), viga
# bridge_b de 0,5 tile em cada lado, face da viga ate 0,56 (a agua), sombra na linha da agua, e em cada ponta a cabeceira
# de 0,5 tile apoiada na margem. Altura de andar 1,0 e colisao livre, como no HGSS (so o desenho sobe).
# Largura: ate 3 tiles, a viga fica por fora dos tiles andaveis (piso de 2 + vigas = 3, a medida do bloco 14); mais
# larga (Route 1, 5 tiles), a viga fica por dentro e o piso sao pistas de 2 tiles lado a lado, espelhadas (as tabuas
# emendam no meio sem risca). Espuma sea_line02 no pe das vigas, como no bloco 14, entre as espumas das margens.
PONTE_Y, PONTE_AGUA, PONTE_VIGA = 0.125, -0.438, 0.5


def pontes(m, tiles, H):
    """Desenha as pontes ('p' e 'P') e devolve o conjunto dos seus tiles."""
    todos = {(x, z) for z in range(GH) for x in range(GW) if tiles[z][x] in "pP"}
    resto = set(todos)

    def peca(mat, pts, uvs, out, n):
        u = [pts[1][i] - pts[0][i] for i in range(3)]; w = [pts[3][i] - pts[0][i] for i in range(3)]
        nn = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
        if sum(a * b for a, b in zip(nn, out)) < 0:
            pts, uvs = pts[::-1], uvs[::-1]
        m.quad(mat, [(*p, u_ * 16, v_ * 16) for p, (u_, v_) in zip(pts, uvs)], n)
    while resto:
        x0, z0 = min(resto, key=lambda c: (c[1], c[0]))
        x1, z1 = x0, z0
        while (x1, z0) in resto:
            x1 += 1
        while (x0, z1) in resto:
            z1 += 1
        cel = {(x, z) for x in range(x0, x1) for z in range(z0, z1)}
        assert cel <= resto, f"ponte fora de esquadro em ({x0},{z0})"
        resto -= cel
        h = H[z0][x0]
        assert all(H[z][x] == h for x, z in cel), f"ponte em desnivel ({x0},{z0})"
        agua = lambda x, z: tiles[z][x] == "~"
        ns = all(agua(x0 - 1, z) and agua(x1, z) for z in range(z0, z1))        # rio dos lados leste/oeste
        lo = all(agua(x, z0 - 1) and agua(x, z1) for x in range(x0, x1))
        assert ns != lo, f"ponte sem margem ({x0},{z0})"
        # s = ao longo da ponte, t = atravessado; P = ponto do mundo; T0/T1 = normal para o lado t menor/maior
        if ns:
            s0, s1, t0, t1 = z0, z1, x0, x1
            P = lambda s, t, y: (t, h + y, s)
            Tn = {-1: ((-1, 0, 0), 0x200), 1: ((1, 0, 0), 0x1FF)}
            Sn = {-1: None, 1: ((0, 0, 1), 0x1FF00000)}                          # a face norte a camera nao ve
            linha = {-1: (0.094, 0x3F25BE9C), 1: (0.125, 0x6CD0D)}
        else:
            s0, s1, t0, t1 = x0, x1, z0, z1
            P = lambda s, t, y: (s, h + y, t)
            Tn = {-1: None, 1: ((0, 0, 1), 0x1FF00000)}
            Sn = {-1: ((-1, 0, 0), 0x200), 1: ((1, 0, 0), 0x1FF)}
            linha = {1: (0.118, 0x12768800)}
        up = (0, 1, 0)
        y, yf, V = PONTE_Y, PONTE_AGUA, PONTE_VIGA
        fora = 0 if t1 - t0 > 3 else V
        a, b = t0 - fora, t1 + fora                      # largura total
        ia, ib = a + V, b - V                            # piso entre as vigas
        cortes = sorted({s0, s1} | {s for s in range(s0, s1) if s % 8 == 0})
        n_pistas = max(1, round((ib - ia) / 2))
        for s_, e_ in zip(cortes, cortes[1:]):
            for k in range(n_pistas):
                p0, p1 = ia + (ib - ia) * k / n_pistas, ia + (ib - ia) * (k + 1) / n_pistas
                u0, u1 = (-31, -1) if ns != bool(k % 2) else (-1, -31)
                peca("bridge_c", [P(s_, p0, y), P(s_, p1, y), P(e_, p1, y), P(e_, p0, y)],
                     [(u0, -16 * s_), (u1, -16 * s_), (u1, -16 * e_), (u0, -16 * e_)], up, UP)
            for lado, ext, inn in ((-1, a, ia), (1, b, ib)):
                peca("bridge_b", [P(s_, inn, y), P(s_, ext, y), P(e_, ext, y), P(e_, inn, y)],
                     [(0, -8 * s_), (8, -8 * s_), (8, -8 * e_), (0, -8 * e_)], up, UP)
                if Tn[lado]:
                    out, n = Tn[lado]
                    peca("bridge_b", [P(s_, ext, y), P(s_, ext, yf), P(e_, ext, yf), P(e_, ext, y)],
                         [(8, -8 * s_), (16, -8 * s_), (16, -8 * e_), (8, -8 * e_)], out, n)
                    d, n = linha[lado]
                    peca("bridge_b", [P(s_, ext, yf), P(s_, ext + lado * d, yf - 0.083), P(e_, ext + lado * d, yf - 0.083),
                                      P(e_, ext, yf)], [(16, 0)] * 4, (out[0], 1, out[2]), n)
        for lado, ext in ((-1, a), (1, b)):              # espuma no pe da viga (todo o vao de agua, ate a da margem)
            q0, q1 = s0 + 0.3, s1 - 0.3
            for (d0, y0, v0), (d1, y1, v1) in (((0.38, -0.6, 64), (0.06, -0.391, 48)), ((0.06, -0.391, 48), (0, -0.091, 40))):
                peca("sea_line02", [P(q0, ext + lado * d0, y0), P(q1, ext + lado * d0, y0), P(q1, ext + lado * d1, y1),
                                    P(q0, ext + lado * d1, y1)], [(16 * q0, v0), (16 * q1, v0), (16 * q1, v1), (16 * q0, v1)],
                     tuple(lado * c for c in (P(0, 1, 0)[0], 0, P(0, 1, 0)[2])), UP)
        for ponta, s_ in ((-1, s0), (1, s1)):            # cabeceiras na margem
            e_ = s_ + ponta * V
            peca("bridge_b", [P(e_, ia, y), P(s_, ia, y), P(s_, ib, y), P(e_, ib, y)], [(0, 5), (9, 5), (9, 3), (0, 3)], up, UP)
            for lado, ext, inn in ((-1, a, ia), (1, b, ib)):
                peca("bridge_b", [P(e_, inn, y), P(s_, inn, y), P(s_, ext, y), P(e_, ext, y)],
                     [(0, -8), (0, 1), (8, 1), (8, -8)], up, UP)
                if Tn[lado]:
                    out, n = Tn[lado]
                    peca("bridge_b", [P(e_, ext, y), P(s_, ext, y), P(s_, ext, yf), P(e_, ext, yf)],
                         [(8, 64), (8, 68), (16, 68), (16, 64)], out, n)
                if Sn[ponta]:
                    out, n = Sn[ponta]
                    peca("bridge_b", [P(e_, inn, y), P(e_, ext, y), P(e_, ext, yf), P(e_, inn, yf)],
                         [(8, 72), (8, 77), (16, 77), (16, 72)], out, n)
            if Sn[ponta]:
                out, n = Sn[ponta]
                peca("bridge_b", [P(e_, ib, y), P(e_, ia, y), P(e_, ia, yf), P(e_, ib, yf)],
                     [(8, 50), (8, 48), (16, 48), (16, 50)], out, n)
    return todos


# (24/12, diretor: "o slope esta bugado, so aparece uma linha", "parede inv + terreno mal acabado") Barranco com a peca
# oficial do HeartGold (material wall01_g, igual nos quatro lados: medida em norte_hg.py nos 580 blocos da matriz 0). A
# peca ocupa 1 tile inteiro, o tile BLOQUEADO do lado baixo: um pe raso, a face e, em cima, uma beirada plana de pedra de
# 0,33 tile. E a beirada que faz aparecer o lado de tras do morro (a face virada para o norte a camera nao ve). Antes a
# face caia sobre o tile em que se anda e o tile bloqueado ficava com chao liso (parede invisivel).
# Perfil reto: (distancia da borda de fora do tile, altura, v); u 256 por tile.
BEIRA_RETA = [(0.0, 0.0, 250), (0.21, 0.1, 202), (0.67, 1.0, 50), (1.0, 1.0, 8)]
# Quina para fora (o alto so na diagonal noroeste) e para dentro (o alto a norte e a oeste): triangulos (x, y, z, u, v)
# copiados do HeartGold (blocos de g(488,46) e g(1314,39); 424 e 355 usos); as outras tres sao giros de 90 graus, com a
# mesma textura, como no original
BEIRA_FORA = [
    ((0, 0.1, 0.79, 271, 457), (0, 0, 1, 255, 505), (0.62, 0, 0.94, 335, 505)), ((0, 0.1, 0.79, 271, 457), (0.62, 0,
    0.94, 335, 505), (0.44, 0.1, 0.75, 335, 457)), ((0.44, 0.1, 0.75, 335, 457), (0.62, 0, 0.94, 335, 505), (0.94, 0,
    0.69, 431, 505)), ((0.44, 0.1, 0.75, 335, 457), (0.94, 0, 0.69, 431, 505), (0.75, 0.1, 0.5, 431, 457)), ((0.75, 0.1,
    0.5, 431, 457), (0.94, 0, 0.69, 431, 505), (1, 0, 0, 511, 505)), ((0.75, 0.1, 0.5, 431, 457), (1, 0, 0, 511, 505),
    (0.79, 0.1, 0, 495, 457)), ((0, 0.1, 0.79, 271, 457), (0.44, 0.1, 0.75, 335, 457), (0, 1, 0.33, 335, 310)), ((0.44,
    0.1, 0.75, 335, 457), (0, 1, 0.33, 335, 310), (0.75, 0.1, 0.5, 431, 457)), ((0, 1, 0.33, 335, 310), (0.75, 0.1, 0.5,
    431, 457), (0.33, 1, 0, 431, 310)), ((0.75, 0.1, 0.5, 431, 457), (0.33, 1, 0, 431, 310), (0.79, 0.1, 0, 495, 457)),
    ((0.33, 1, 0, 431, 56), (0, 1, 0, 383, 8), (0, 1, 0.33, 335, 56))]
BEIRA_DENTRO = [
    ((0.33, 1, 1, 224, 48), (0.79, 0.1, 1, 224, 200), (0.33, 1, 0.33, 146, 48)), ((0.79, 0.1, 1, 224, 200), (0.33, 1,
    0.33, 146, 48), (0.89, 0.1, 0.89, 146, 200)), ((0.33, 1, 0.33, 146, 48), (0.89, 0.1, 0.89, 146, 200), (1, 0.1, 0.79,
    224, 200)), ((1, 0.1, 0.79, 224, -54), (0.89, 0.1, 0.89, 146, -54), (1, 0, 1, 146, -7)), ((0.89, 0.1, 0.89, 146,
    -54), (1, 0, 1, 146, -7), (0.79, 0.1, 1, 224, -54)), ((0, 1, 0, 768, 7), (0, 1, 1, 512, 7), (0.33, 1, 1, 512, 51)),
    ((0, 1, 0, 768, 7), (0.33, 1, 1, 512, 51), (0.33, 1, 0.33, 655, 51)), ((1, 1, 0, 512, 7), (0, 1, 0, 256, 7), (0.33,
    1, 0.33, 386, 51)), ((1, 1, 0, 512, 7), (0.33, 1, 0.33, 386, 51), (1, 1, 0.33, 512, 51)), ((1, 1, 0.33, 224, 48),
    (0.33, 1, 0.33, 146, 48), (1, 0.1, 0.79, 224, 200))]
# Boca de caverna (24/12, aprovada em 23/12): a peca "cavehole" do HeartGold, copiada do bloco 82 (Route 42, a gruta de g(436,171)),
# com a mesma medida em todas as grutas da matriz. Triangulos (x a partir do centro do tile do warp, y do chao, z da borda
# norte do tile, u, v). Como no original, a face do barranco abre VAO_BOCA para cada lado do centro, e atras da boca sobe um
# segundo nivel de pedra (la o modelo passa 0,8 tile da primeira beira): ver o morrinho em gba2grade.CONSTRUCOES
BOCA = [
    ((-1.25, 1.125, -0.5, 84, 166), (-0.875, 1.125, 0.322, 191, 251), (-0.625, 1.562, -0.193, 208, 141)), ((-1.25,
    1.125, -0.5, 84, 166), (-0.625, 1.562, -0.193, 208, 141), (-0.875, 1.562, -0.75, 177, 48)), ((-0.875, 1.562,
    -0.75, 177, 48), (-0.625, 1.562, -0.193, 208, 141), (-0.375, 1.812, -0.068, 293, 114)), ((-0.875, 1.562, -0.75,
    177, 48), (-0.375, 1.812, -0.068, 293, 114), (-0.375, 1.812, -0.75, 289, 16)), ((-0.375, 1.812, -0.75, 289, 16),
    (-0.375, 1.812, -0.068, 293, 114), (0, 1.812, -0.068, 369, 114)), ((-0.375, 1.812, -0.75, 289, 16), (0, 1.812,
    -0.068, 369, 114), (0, 1.812, -0.75, 369, 7)), ((0, 1.812, -0.75, 369, 7), (0, 1.812, -0.068, 369, 114), (0.375,
    1.812, -0.068, 293, 114)), ((0, 1.812, -0.75, 369, 7), (0.375, 1.812, -0.068, 293, 114), (0.375, 1.812, -0.75,
    289, 16)), ((0.375, 1.812, -0.75, 289, 16), (0.375, 1.812, -0.068, 293, 114), (0.625, 1.562, -0.193, 208, 141)),
    ((0.375, 1.812, -0.75, 289, 16), (0.625, 1.562, -0.193, 208, 141), (0.875, 1.562, -0.75, 177, 48)), ((0.875,
    1.562, -0.75, 177, 48), (0.625, 1.562, -0.193, 208, 141), (0.875, 1.125, 0.322, 191, 251)), ((0.875, 1.562, -0.75,
    177, 48), (0.875, 1.125, 0.322, 191, 251), (1.25, 1.125, -0.5, 84, 166)), ((0.375, 1.125, 0.047, 352, 304),
    (0.562, 0.062, 0.588, 352, 496), (0.875, 0.062, 1.237, 240, 496)), ((0.375, 1.125, 0.047, 352, 304), (0.875,
    0.062, 1.237, 240, 496), (0.5, 1.125, 0.447, 272, 304)), ((0.5, 1.125, 0.447, 272, 304), (0.875, 0.062, 1.237,
    240, 496), (1.25, 0.062, 1.112, 155, 473)), ((0.5, 1.125, 0.447, 272, 304), (1.25, 0.062, 1.112, 155, 473),
    (0.875, 1.125, 0.322, 191, 251)), ((0.875, 1.125, 0.322, 191, 251), (1.25, 0.062, 1.112, 155, 473), (1.75, 0.062,
    0, 14, 416)), ((0.875, 1.125, 0.322, 191, 251), (1.75, 0.062, 0, 14, 416), (1.25, 1.125, -0.5, 84, 166)),
    ((-0.562, 0.062, 0.588, 352, 496), (-0.375, 1.125, 0.047, 352, 304), (-0.625, 1.125, 0.447, 272, 304)), ((-0.562,
    0.062, 0.588, 352, 496), (-0.625, 1.125, 0.447, 272, 304), (-0.875, 0.062, 1.237, 240, 496)), ((-0.875, 0.062,
    1.237, 240, 496), (-0.625, 1.125, 0.447, 272, 304), (-0.875, 1.125, 0.322, 191, 251)), ((-0.875, 0.062, 1.237,
    240, 496), (-0.875, 1.125, 0.322, 191, 251), (-1.25, 0.062, 1.112, 155, 473)), ((-1.25, 0.062, 1.112, 155, 473),
    (-0.875, 1.125, 0.322, 191, 251), (-1.25, 1.125, -0.5, 84, 166)), ((-1.25, 0.062, 1.112, 155, 473), (-1.25, 1.125,
    -0.5, 84, 166), (-1.75, 0.062, 0, 14, 416)), ((0.375, 1.125, 0.047, 352, 304), (0.25, 1.5, 0.197, 320, 224), (0,
    1.5, 0.197, 368, 224)), ((0.375, 1.125, 0.047, 352, 304), (0, 1.5, 0.197, 368, 224), (0, 1.125, 0.047, 368, 304)),
    ((0, 1.125, 0.047, 368, 304), (0, 1.5, 0.197, 368, 224), (-0.25, 1.5, 0.197, 320, 224)), ((0, 1.125, 0.047, 368,
    304), (-0.25, 1.5, 0.197, 320, 224), (-0.375, 1.125, 0.047, 352, 304)), ((0.25, 1.5, 0.197, 320, 224), (0.375,
    1.812, -0.068, 293, 114), (0, 1.812, -0.068, 369, 114)), ((0.25, 1.5, 0.197, 320, 224), (0, 1.812, -0.068, 369,
    114), (0, 1.5, 0.197, 368, 224)), ((0, 1.5, 0.197, 368, 224), (0, 1.812, -0.068, 369, 114), (-0.375, 1.812,
    -0.068, 293, 114)), ((0, 1.5, 0.197, 368, 224), (-0.375, 1.812, -0.068, 293, 114), (-0.25, 1.5, 0.197, 320, 224)),
    ((0, 0.062, 1.237, 504, 503), (0.875, 0.062, 1.237, 395, 503), (0.562, 0.062, 0.588, 450, 375)), ((0, 0.062,
    1.237, 504, 503), (0.562, 0.062, 0.588, 450, 375), (0, 0.062, 0.588, 504, 375)), ((0, 0.062, 0.588, 504, 375),
    (0.562, 0.062, 0.588, 450, 375), (0.375, 1.125, 0.047, 450, 183)), ((0, 0.062, 0.588, 504, 375), (0.375, 1.125,
    0.047, 450, 183), (0, 1.125, 0.047, 504, 183)), ((0, 1.125, 0.047, 504, 183), (-0.375, 1.125, 0.047, 450, 183),
    (-0.562, 0.062, 0.588, 450, 375)), ((0, 1.125, 0.047, 504, 183), (-0.562, 0.062, 0.588, 450, 375), (0, 0.062,
    0.588, 504, 375)), ((0, 0.062, 0.588, 504, 375), (-0.562, 0.062, 0.588, 450, 375), (-0.875, 0.062, 1.237, 395,
    503)), ((0, 0.062, 0.588, 504, 375), (-0.875, 0.062, 1.237, 395, 503), (0, 0.062, 1.237, 504, 503)), ((0.625,
    1.562, -0.193, 208, 141), (0.375, 1.812, -0.068, 293, 114), (0.875, 1.125, 0.322, 191, 251)), ((0.375, 1.812,
    -0.068, 293, 114), (0.25, 1.5, 0.197, 320, 224), (0.875, 1.125, 0.322, 191, 251)), ((0.875, 1.125, 0.322, 191,
    251), (0.25, 1.5, 0.197, 320, 224), (0.5, 1.125, 0.447, 272, 304)), ((0.25, 1.5, 0.197, 320, 224), (0.375, 1.125,
    0.047, 352, 304), (0.5, 1.125, 0.447, 272, 304)), ((-0.375, 1.125, 0.047, 352, 304), (-0.25, 1.5, 0.197, 320,
    224), (-0.625, 1.125, 0.447, 272, 304)), ((-0.25, 1.5, 0.197, 320, 224), (-0.875, 1.125, 0.322, 191, 251),
    (-0.625, 1.125, 0.447, 272, 304)), ((-0.625, 1.562, -0.193, 208, 141), (-0.875, 1.125, 0.322, 191, 251), (-0.375,
    1.812, -0.068, 293, 114)), ((-0.875, 1.125, 0.322, 191, 251), (-0.25, 1.5, 0.197, 320, 224), (-0.375, 1.812,
    -0.068, 293, 114))]
VAO_BOCA = 0.88
BOCA_CAVERNA = {"StormSummit": [(7, 13)]}                # tile do warp, no mapa do GBA
# mapas ja passados para a peca oficial, por lote (o conversor usa a mesma lista: gba2grade.beiras)
BEIRA_OFICIAL = {"Dawnmere", "Route1", "Harvestvale", "Route2", "Brisa", "Route3",                 # lote 1
                 "Route4", "Tradepost", "Route5", "Pillarton", "Route6", "Serenia",               # lote 2 (24/12)
                 "Route7", "Horizon", "Route8", "Voltara", "Route9", "Route10", "Tidemouth", "Route11", "Route12",   # lote 3
                 "Passway", "StormTrail", "StormRidge", "StormSummit"}                            # lote 4
# costa alta: faixa de mar encostada no lado norte do mapa que vira terra na altura da agua, com a margem oficial e o barranco
# encostado no alto (x0, y0, x1, y1 no mapa, fim exclusivo). Passway (24/12): a terra fica 4 niveis acima do mar; o jogador
# embarcava, sumia atras da beirada e nao desembarcava
COSTA_ALTA = {"Passway": (0, -4, 36, 0)}
# mapas com o alto de areia ou calcado: o mesmo barranco com a borda de terra (wall01_d), como o HeartGold faz onde a
# areia encosta na beirada (g(1162,117), com a mesma escada); com wall01_g ficava um filete de grama sobre a areia
BEIRA_AREIA = {"Pillarton"}


def giro(tri, k):
    """triangulo da peca de quina girado k vezes 90 graus (noroeste -> nordeste -> sudeste -> sudoeste)"""
    for _ in range(k):
        tri = [(1 - z, y, x, u, v) for x, y, z, u, v in tri]
    return tri


def build_mesh(g):
    g = setas(g)
    rocha_tiles, rochas = pedras(g["tiles"])
    g = dict(g, tiles=rocha_tiles)
    tiles = g["tiles"]
    H, ramps = heights(g)
    H_real, H = H, [list(r) for r in H]
    for (x0, z0, x1, z1), nivel in RECUO_DO_BARRANCO:
        for z in range(z0 + _DESLOC, z1 + _DESLOC):
            for x in range(x0 + _DESLOC, x1 + _DESLOC):
                assert tiles[z][x] in "#T" and H[z][x] > nivel, ("RECUO_DO_BARRANCO", x, z)
                H[z][x] = nivel
    ramp_cells = {(x, z) for x, z0, z1, _, _ in ramps for z in range(z0, z1)}
    m = Mesh()
    guarda = {(x, z) for z in range(GH) for x in range(GW) if tiles[z][x] == "P"}      # guarda-corpo (cerca) na ponte
    ponte = pontes(m, tiles, H)
    if ponte:                                            # embaixo da ponte o rio continua (sem margem: a ponte cobre)
        tiles = ["".join("~" if c in "pP" else c for c in r) for r in tiles]
        g = dict(g, tiles=tiles)
    # chao plano: por (material, altura), sem rampas
    groups = {}

    # Chao dos bloqueados (construcao, porta, objeto, rocha do penhasco): cada grupo ligado deles pega o chao da
    # maioria dos vizinhos andaveis em volta do grupo. Na areia ou na calcada, a parte da planta do GBA que o modelo
    # nao cobre aparecia como um quadrado de grama (construcoes da praia, lampioes; auditoria de 25/11).
    piso_bloq = {}
    for z0 in range(GH):
        for x0 in range(GW):
            if tiles[z0][x0] not in "BSD#" or (x0, z0) in piso_bloq:
                continue
            comp, pilha, viz = [], [(x0, z0)], []
            piso_bloq[(x0, z0)] = None
            while pilha:
                x, z = pilha.pop(); comp.append((x, z))
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, zz = x + dx, z + dz
                    if not (0 <= xx < GW and 0 <= zz < GH):
                        continue
                    c2 = tiles[zz][xx]
                    if c2 in "BSD#":
                        if (xx, zz) not in piso_bloq:
                            piso_bloq[(xx, zz)] = None; pilha.append((xx, zz))
                    elif c2 not in "T~R":
                        viz.append(c2)
            mat = "road01" if viz and sum(v == "=" for v in viz) * 2 > len(viz) else None
            for k in comp:
                piso_bloq[k] = mat

    for x0, z0, x1, z1 in PISO_CAMINHO:
        for z in range(z0 + _DESLOC, z1 + _DESLOC + 1):
            for x in range(x0 + _DESLOC, x1 + _DESLOC + 1):
                if 0 <= x < GW and 0 <= z < GH and tiles[z][x] == "B":
                    piso_bloq[(x, z)] = "road01"

    global GRAMA_ESTREITA, DIVISAS
    DIVISAS = []
    if g.get("mapas"):
        tiles, DIVISAS = divisas(tiles, g["alturas"], g["mapas"])
    tiles, piso_cam, GRAMA_ESTREITA = grama_estreita(tiles, g["alturas"], piso_bloq)
    for k in piso_cam:
        piso_bloq[k] = "road01"

    def piso(x, z):
        return piso_bloq.get((x, z)) or FLOOR[tiles[z][x]]

    def de_areia(x, z):
        return any(a <= x - _DESLOC <= c and b <= z - _DESLOC <= d for a, b, c, d in CAMINHO_DE_AREIA)
    for z in range(GH):
        for x in range(GW):
            if (x, z) in ramp_cells:
                continue
            c = tiles[z][x]
            mat = piso(x, z)
            if mat == "road01" and de_areia(x, z):
                mat = "areia"
            if mat:
                groups.setdefault((mat, H[z][x]), set()).add((x, z))
    for (mat, h), cells in sorted(groups.items()):
        if mat == "wall01_g":
            # topo da pedra solta (R): so o miolo de rocha da textura (v 64-224), um quad por tile; com o u/v corrido
            # do chao aparecia a faixa de grama da beira do penhasco no meio do topo, como rocha rasgada (23/12)
            for x, z in sorted(cells):
                u0 = 256 * (x - 16)
                m.quad(mat, [(x, h, z + 1, u0, 224), (x + 1, h, z + 1, u0 + 256, 224), (x + 1, h, z, u0 + 256, 64), (x, h, z, u0, 64)])
            continue
        for r in rects(cells):
            m.flat(mat, r, h + (0.01 if mat in ("road01", "areia") else 0))
    # forro de grama 0,03 tile abaixo do chao, em retangulos grandes: onde dois quads do chao se encontram com
    # vertices em posicoes diferentes (junta em T), o DS deixa escapar pixels do fundo preto; com o forro, o que
    # aparece na fresta e grama (os "pontinhos/linhas pretas" entre tiles da auditoria de 25/11)
    # 23/12: embaixo do caminho o forro e de caminho (road01, com o mesmo u/v corrido): com forro de grama a fresta de
    # uma junta em T no meio do caminho aparecia como um risquinho verde na areia (Route 3, abaixo de (76,161))
    under = {}
    for (mat, h), cells in groups.items():
        under.setdefault((mat if mat in ("road01", "areia") else "grass01", h), set()).update(cells)
    for (mat, h), cells in sorted(under.items()):
        for r in rects(cells, 8):
            m.flat(mat, r, h - 0.03)
    for x0, x1, z in MEIO_FIO:
        a, b, z = x0 + _DESLOC, x1 + 1 + _DESLOC, z + _DESLOC
        y = H[z][a] + 0.02
        m.quad("meio_fio", [(a, y, z + 0.75, 298, 0), (b, y, z + 0.75, 298, -150 * (b - a)), (b, y, z, 113, -150 * (b - a)), (a, y, z, 113, 0)])
    # agua: duas camadas meio tile abaixo do chao, como no HGSS
    water = {(x, z) for z in range(GH) for x in range(GW) if tiles[z][x] == "~"}
    for hz in sorted({H[z][x] for x, z in water}):
        cells = {(x, z) for x, z in water if H[z][x] == hz}
        for r in rects(cells):
            m.flat("sea_un", r, hz - 0.56); m.flat("sea_on", r, hz - 0.5)
    # rampas: superficie inclinada (terra), um quad por coluna
    esc_cells = {(x, zc) for x0, x1, zc, _, _ in g["escadas"] for x in range(x0, x1 + 1)}

    def face(mat, pts, uvs, out, n):
        """Quad (ou triangulo, com o ultimo ponto repetido) virado para out."""
        u = [pts[1][i] - pts[0][i] for i in range(3)]; w = [pts[-1][i] - pts[0][i] for i in range(3)]
        if pts[-1] == pts[-2]:
            w = [pts[2][i] - pts[0][i] for i in range(3)]
        nn = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
        if sum(a * b for a, b in zip(nn, out)) < 0:
            pts, uvs = pts[::-1], uvs[::-1]
        m.quad(mat, [(*p, *t) for p, t in zip(pts, uvs)], n)
    # escada de pedra copiada da Route 46 (bloco 114, x 16,81-20,19): degraus entre as beiras (v 16 em cima -> 368
    # embaixo = 3 degraus); em cada lado, de fora para dentro: o meio-fio, uma barra de 0,25 tile (de 0,19 fora a 0,06
    # dentro da beira), 0,12 acima do patamar no topo e 0,36 acima do chao no pe, com o topo terracota (u 1-7, v 25-27
    # da textura slope) e os lados vermelho-escuros (u 1-3 / 6-7, v 30-31); e a ponta dos degraus, faixa de 0,25 tile no
    # nivel dos degraus (u 31 -> 9 ao longo da descida, v 24 -> 32 para dentro). A face de fora da barra desce abaixo do
    # chao e esconde a ponta da face do penhasco vizinho. (23/12: antes a barra tinha 0,5 tile e os lados pegavam a
    # regiao dos degraus da textura, com um retangulo cinza no meio)
    MF_OUT, MF_MID, MF_IN, MF_TOP, MF_PE = 0.19, 0.06, 0.31, 0.12, 0.36
    ESCURO_FORA, ESCURO_DENTRO = [(16, 480), (48, 480), (48, 496), (16, 496)], [(96, 480), (112, 480), (112, 496), (96, 496)]
    for x0, x1, zc, hn, hs in g["escadas"]:
        X0, X1, za, zb = x0, x1 + 1, zc, zc + 1
        k = 1 / math.hypot(1, hn - hs)
        a, b = X0 + MF_IN, X1 - MF_IN
        face("slope", [(a, hn, za), (b, hn, za), (b, hs, zb), (a, hs, zb)],
             [(0, 16), (int(134 * (b - a)), 16), (int(134 * (b - a)), 368), (0, 368)], (0, 1, 1), nrm(0, 0.72, 0.7))
        fundo = hs - 0.07
        for e, s_ in ((X0, -1), (X1, 1)):                # s_: lado de fora
            xo, xm, xi = e + s_ * MF_OUT, e - s_ * MF_MID, e - s_ * MF_IN
            # ponta dos degraus (no nivel dos degraus)
            face("slope", [(xm, hn, za), (xi, hn, za), (xi, hs, zb), (xm, hs, zb)],
                 [(496, 384), (496, 512), (144, 512), (144, 384)], (0, 1, 1), nrm(0, 0.72, 0.7))
            yt = lambda z: hn + MF_TOP if z <= za + 0.25 else hn + MF_TOP + (hs + MF_PE - hn - MF_TOP) * (z - za - 0.25) / 0.75
            T = [(za, yt(za)), (za + 0.25, yt(za + 0.25)), (zb, yt(zb))]
            for n_, ((z_0, y_0), (z_1, y_1)) in enumerate(zip(T, T[1:])):
                uvt = [(16, 400), (64, 400), (64, 432), (16, 432)] if n_ == 0 else [(80, 416), (112, 416), (112, 432), (80, 432)]
                face("slope", [(xo, y_0, z_0), (xm, y_0, z_0), (xm, y_1, z_1), (xo, y_1, z_1)], uvt, (0, 1, 0.3),
                     UP if n_ == 0 else nrm(0, 0.72, 0.7))
                face("slope", [(xo, y_0, z_0), (xo, y_1, z_1), (xo, fundo, z_1), (xo, fundo, z_0)], ESCURO_FORA,
                     (s_, 0, 0), nrm(s_, 0, 0))
                d0, d1 = hn + (hs - hn) * (z_0 - za), hn + (hs - hn) * (z_1 - za)
                face("slope", [(xm, y_0, z_0), (xm, y_1, z_1), (xm, d1, z_1), (xm, d0, z_0)], ESCURO_DENTRO,
                     (-s_, 0, 0), nrm(-s_, 0, 0))
            face("slope", [(xo, hs + MF_PE, zb), (xm, hs + MF_PE, zb), (xm, fundo, zb), (xo, fundo, zb)], ESCURO_FORA,
                 (0, 0, 1), nrm(0, 0, 0.998))
            face("slope", [(xo, hn + MF_TOP, za), (xm, hn + MF_TOP, za), (xm, hn - 0.07, za), (xo, hn - 0.07, za)],
                 ESCURO_FORA, (0, 0, -1), nrm(0, 0, -1))
    for x, z0, z1, hn, hs in ramps:
        if (x, z0) in esc_cells:
            continue
        k = (hs - hn) / (z1 - z0)
        n = nrm(0, 1 / math.hypot(1, k), -k / math.hypot(1, k))
        m.quad("road01", [(x, hs + 0.01, z1, 256 * (x - 16), 256 * (z1 - 16)), (x + 1, hs + 0.01, z1, 256 * (x - 15), 256 * (z1 - 16)),
                          (x + 1, hn + 0.01, z0, 256 * (x - 15), 256 * (z0 - 16)), (x, hn + 0.01, z0, 256 * (x - 16), 256 * (z0 - 16))], n)
    # margem: faixas pond_line e sea_line02 ao longo da aresta agua/terra, com a face virada para a agua e para cima
    bank_edges = []

    def bank(x, z, dx, dz, water_first, h):
        """Guarda a aresta agua/terra; as arestas retas seguidas viram uma faixa so (ate MAXQ tiles, sem cruzar divisa
        de bloco) em emit_banks()."""
        if dz:
            bank_edges.append(("h", z + 1, x, 1 if water_first else -1, h))
        else:
            bank_edges.append(("v", x + 1, z, 1 if water_first else -1, h))

    def emit_banks():
        runs = []
        for e in sorted(bank_edges):
            o, c, a, land, h = e
            if runs and runs[-1][:2] == (o, c) and runs[-1][3] == land and runs[-1][4] == h and runs[-1][2][1] == a \
                    and runs[-1][2][1] - runs[-1][2][0] < MAXQ and a % 32:
                runs[-1][2][1] = a + 1
            else:
                runs.append([o, c, [a, a + 1], land, h])
        for o, c, (a0, a1), land, h in runs:
            pt = (lambda t, d, y: (t, y, c + land * d)) if o == "h" else (lambda t, d, y: (c + land * d, y, t))
            toward_water = (0, 0, -land) if o == "h" else (-land, 0, 0)
            for prof, mat in ((POND_LINE, "pond_line"), (SEA_LINE, "sea_line02")):
                for (d0, y0, v0), (d1, y1, v1) in zip(prof, prof[1:]):
                    A, B = pt(a0, d0, y0 - 1 + h), pt(a1, d0, y0 - 1 + h)
                    C, D = pt(a1, d1, y1 - 1 + h), pt(a0, d1, y1 - 1 + h)
                    q = [(*A, 256 * a0, v0), (*B, 256 * a1, v0), (*C, 256 * a1, v1), (*D, 256 * a0, v1)]
                    u = [B[i] - A[i] for i in range(3)]; w = [D[i] - A[i] for i in range(3)]
                    n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
                    if n[0] * toward_water[0] + n[1] + n[2] * toward_water[2] < 0:
                        q = q[::-1]
                    m.quad(mat, q, nrm(toward_water[0] * 0.5, 0.85, toward_water[2] * 0.5))

    # cantos convexos da agua (terra nos dois lados perpendiculares): o mesmo perfil girado um quarto de volta em torno
    # da quina, em 3 segmentos, fechando o corte entre as duas faixas retas
    def is_w(xx, zz):
        return 0 <= xx < GW and 0 <= zz < GH and tiles[zz][xx] == "~"
    for z in range(GH):
        for x in range(GW):
            if not is_w(x, z):
                continue
            for sx, sz in ((1, -1), (1, 1), (-1, -1), (-1, 1)):
                if is_w(x + sx, z) or is_w(x, z + sz):
                    continue                             # nao e canto convexo
                cx, cz = x + (1 if sx > 0 else 0), z + (1 if sz > 0 else 0)
                h = H[z][x]
                a0 = math.atan2(sz, 0)                   # direcao da terra no lado de z
                a1 = math.atan2(0, sx)                   # direcao da terra no lado de x
                if abs(a1 - a0) > math.pi:
                    a1 += 2 * math.pi if a1 < a0 else -2 * math.pi
                steps = [a0, a1]                     # canto em 1 segmento (chanfro): orcamento de vertices
                for prof, mat in ((POND_LINE, "pond_line"), (SEA_LINE, "sea_line02")):
                    for (d0, y0, v0), (d1, y1, v1) in zip(prof, prof[1:]):
                        for t0, t1 in zip(steps, steps[1:]):
                            P = lambda t, d, y: (cx + d * math.cos(t), y - 1 + h, cz + d * math.sin(t))
                            A, B, C, D = P(t0, d0, y0), P(t1, d0, y0), P(t1, d1, y1), P(t0, d1, y1)
                            uu0, uu1 = 256 * (t0 - a0) * 0.6, 256 * (t1 - a0) * 0.6
                            q = [(*A, uu0, v0), (*B, uu1, v0), (*C, uu1, v1), (*D, uu0, v1)]
                            u = [B[i] - A[i] for i in range(3)]; w = [D[i] - A[i] for i in range(3)]
                            n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
                            # a face visivel aponta para a agua (para dentro da quina) e para cima
                            tw = (-(math.cos(t0) + math.cos(t1)), -(math.sin(t0) + math.sin(t1)))
                            if n[0] * tw[0] + n[1] + n[2] * tw[1] < 0:
                                q = q[::-1]
                            m.quad(mat, q, nrm(tw[0] * 0.25, 0.85, tw[1] * 0.25))

    # cantos concavos da lagoa = quina de terra entrando na agua (agua nos dois lados perpendiculares do tile de terra
    # e na diagonal): o perfil gira pelo lado da agua em volta da quina, fechando o corte entre as faixas
    for z in range(GH):
        for x in range(GW):
            if is_w(x, z):
                continue
            for sx, sz in ((1, -1), (1, 1), (-1, -1), (-1, 1)):
                if not (is_w(x + sx, z) and is_w(x, z + sz) and is_w(x + sx, z + sz)) or (x + sx - _DESLOC, z - _DESLOC) in SEM_MARGEM:
                    continue
                px, pz = x + (1 if sx > 0 else 0), z + (1 if sz > 0 else 0)
                h = H[z][x]
                a0, a1 = math.atan2(0, sx), math.atan2(sz, 0)     # direcoes da agua
                if abs(a1 - a0) > math.pi:
                    a1 += 2 * math.pi if a1 < a0 else -2 * math.pi
                steps = [a0, a1]                     # canto em 1 segmento (chanfro): orcamento de vertices
                for prof, mat in ((POND_LINE, "pond_line"), (SEA_LINE, "sea_line02")):
                    for (d0, y0, v0), (d1, y1, v1) in zip(prof, prof[1:]):
                        for t0, t1 in zip(steps, steps[1:]):
                            P = lambda t, d, y: (px - d * math.cos(t), y - 1 + h, pz - d * math.sin(t))
                            A, B, C, D = P(t0, d0, y0), P(t1, d0, y0), P(t1, d1, y1), P(t0, d1, y1)
                            uu0, uu1 = 256 * (t0 - a0) * 0.6, 256 * (t1 - a0) * 0.6
                            q = [(*A, uu0, v0), (*B, uu1, v0), (*C, uu1, v1), (*D, uu0, v1)]
                            u = [B[i] - A[i] for i in range(3)]; w = [D[i] - A[i] for i in range(3)]
                            n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
                            tw = (math.cos(t0) + math.cos(t1), math.sin(t0) + math.sin(t1))
                            if n[0] * tw[0] + n[1] + n[2] * tw[1] < 0:
                                q = q[::-1]
                            m.quad(mat, q, nrm(tw[0] * 0.25, 0.85, tw[1] * 0.25))

    # faces de penhasco: toda aresta entre tiles nao-rampa com alturas diferentes
    def top(x, z):
        return H[z][x] - (0.5 if tiles[z][x] == "~" else 0)
    ret = [r for k, r in g.get("mapas", {}).items() if k in BEIRA_OFICIAL] + BARRANCO_FORA + BARRANCO_LIGA
    ret += [(g["mapas"][k][0] + a, g["mapas"][k][1] + b, g["mapas"][k][0] + c, g["mapas"][k][1] + d)
            for k, (a, b, c, d) in COSTA_ALTA.items() if k in g.get("mapas", {})]
    oficial = lambda x, z: any(a <= x - _DESLOC < c and b <= z - _DESLOC < d for a, b, c, d in ret)
    peca = {(x, z) for z in range(GH) for x in range(GW) if tiles[z][x] in "#T" and (x, z) not in ramp_cells and oficial(x, z)}
    peca |= {(x, z) for a, b, c, d in BARRANCO_LIGA for z in range(b + _DESLOC, d + _DESLOC) for x in range(a + _DESLOC, c + _DESLOC)
             if tiles[z][x] in "B." and (x, z) not in ramp_cells}
    # dentro da mata (arvore com arvore no alto e em volta) a beirada so aparecia em retalhos entre as copas: la fica a face reta
    mata = lambda x, z: all(tiles[b][a] == "T" for a in range(max(0, x - 1), min(GW, x + 2)) for b in range(max(0, z - 1), min(GH, z + 2))
                            if (a, b) == (x, z) or (a, b) not in ramp_cells and H[b][a] > H[z][x])
    peca = {t for t in peca if not mata(*t)}

    areia = [r for k, r in g.get("mapas", {}).items() if k in BEIRA_AREIA]
    parede = lambda x, z: "wall01_d" if any(a <= x - _DESLOC < c and b <= z - _DESLOC < d for a, b, c, d in areia) else "wall01_g"

    def alto(x, z, dx, dz):
        """desnivel do vizinho seco e sem rampa acima do tile (0 = nao sobe)"""
        xx, zz = x + dx, z + dz
        if not (0 <= xx < GW and 0 <= zz < GH) or (xx, zz) in ramp_cells or tiles[zz][xx] == "~":
            return 0
        return max(0, H[zz][xx] - H[z][x])

    liga = lambda x, z: any(a <= x - _DESLOC < c and b <= z - _DESLOC < d for a, b, c, d in BARRANCO_LIGA)

    def beiras_oficiais():
        """barranco dentro do tile bloqueado do lado baixo, com a peca do HeartGold (BEIRA_RETA, _FORA, _DENTRO)"""
        retas = []
        # tile de mato na quina da pedra: a peca passa por baixo do mato e o tile continua com encontros
        mato = {(x, z) for z in range(1, GH - 1) for x in range(1, GW - 1) if tiles[z][x] == "e" and oficial(x, z) and
                not any(alto(x, z, *d) for d in ((0, -1), (1, 0), (0, 1), (-1, 0))) and
                any(alto(x, z, dx, dz) and (x + dx, z) in peca and (x, z + dz) in peca for dx in (-1, 1) for dz in (-1, 1))}
        for x, z in sorted(peca | mato, key=lambda t: (t[1], t[0])):
            N, L, S, O = (alto(x, z, *d) for d in ((0, -1), (1, 0), (0, 1), (-1, 0)))
            y = H[z][x]; feitos = set()
            for k, (a, b) in enumerate(((N, O), (L, N), (S, L), (O, S))):       # quina para dentro
                if a and a == b:
                    feitos |= {k, (k - 1) % 4}
                    for tri in BEIRA_DENTRO:
                        canto(giro(tri, k), x, y, z, a)
            for k, a in enumerate((N, L, S, O)):
                if a and k not in feitos:
                    retas.append((k, x, z, y, a))
            # quina para fora: o alto so na diagonal (noroeste, nordeste, sudeste, sudoeste)
            for k, ((dx, dz), a, b) in enumerate((((-1, -1), N, O), ((1, -1), N, L), ((1, 1), S, L), ((-1, 1), S, O))):
                d = alto(x, z, dx, dz)
                if dz == 1 and d > b > 0 == a and liga(x, z):   # a parede alta do sul acaba ao lado da mais baixa: a ponta dela ganha a quina
                    for tri in BEIRA_FORA:
                        canto(giro(tri, k), x, y, z, d)
                if not a and not b and d:
                    for tri in BEIRA_FORA:
                        canto(giro(tri, k), x, y, z, alto(x, z, dx, dz))
        # lado reto: tiles seguidos viram uma peca so (ate MAXQ, sem cruzar divisa de bloco)
        falta = set(retas)
        bocas = [(r[0] + bx + _DESLOC, r[1] + bz + _DESLOC) for k_, r in g.get("mapas", {}).items() for bx, bz in BOCA_CAVERNA.get(k_, ())]
        for bx, bz in bocas:
            assert (bx - 1, bz) in peca and (bx + 1, bz) in peca, ("boca fora do barranco", bx, bz)
            for tri in BOCA:
                p = [(bx + 0.5 + q[0], H[bz][bx] + q[1], bz + q[2]) for q in tri]
                e, f = [p[1][i] - p[0][i] for i in range(3)], [p[2][i] - p[0][i] for i in range(3)]
                n = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]]
                s = math.sqrt(sum(c * c for c in n)) or 1
                n = [c / s for c in n]
                m.quad("cavehole", [(*p[i], tri[i][3], tri[i][4]) for i in (0, 1, 2, 2)], nrm(*(max(-0.998, min(c, 0.998)) for c in n)))
        for t in sorted(retas):
            if t not in falta:
                continue
            k, x, z, y, a = t; n = 1; passo = (1, 0) if k % 2 == 0 else (0, 1)
            seg = lambda n: (k, x + passo[0] * n, z + passo[1] * n, y, a)
            while n < MAXQ and seg(n) in falta and ((x if k % 2 == 0 else z) + n) % 32:
                n += 1
            for i in range(n):
                falta.discard(seg(i))
            # o vao da boca de caverna corta a face dos tiles vizinhos
            c0 = max([bx + 0.5 + VAO_BOCA - x for bx, bz in bocas if k == 0 and bz == z and bx < x < bx + 0.5 + VAO_BOCA] + [0])
            c1 = min([bx + 0.5 - VAO_BOCA - x for bx, bz in bocas if k == 0 and bz == z and x <= bx - 1 < x + n] + [n])
            for (d0, y0, v0), (d1, y1, v1) in zip(BEIRA_RETA, BEIRA_RETA[1:]):
                def P(c, d, yy):                         # c ao longo da beira; d a partir da borda de fora do tile
                    return {0: (x + c, y + yy * a, z + 1 - d), 2: (x + c, y + yy * a, z + d),
                            1: (x + d, y + yy * a, z + c), 3: (x + 1 - d, y + yy * a, z + c)}[k]
                fx, fz = {0: (0, 1), 1: (-1, 0), 2: (0, -1), 3: (1, 0)}[k]      # para onde a face olha
                m_ = math.hypot(d1 - d0, (y1 - y0) * a); ny, nh = (d1 - d0) / m_, (y1 - y0) * a / m_
                u = lambda c: 256 * ((x if k % 2 == 0 else z) + c)
                face(parede(x, z), [P(c0, d0, y0), P(c1, d0, y0), P(c1, d1, y1), P(c0, d1, y1)],
                     [(u(c0), v0), (u(c1), v0), (u(c1), v1), (u(c0), v1)], (fx * nh, ny, fz * nh), nrm(fx * nh, ny, fz * nh))

        # (28/12, prainha) lances de um nivel ao lado de um barranco que tambem desce: o barranco lateral muda de altura de uma
        # linha para a outra (tampa virada para o sul) e a ponta do degrau fica aberta do lado (tampa para fora). So em BARRANCO_FORA
        fora = lambda x, z: any(a <= x - _DESLOC < c and b <= z - _DESLOC < d for a, b, c, d in BARRANCO_FORA + BARRANCO_LIGA + BARRANCO_TAMPA)
        lados = {(k, x, z): (y, a) for k, x, z, y, a in retas if fora(x, z)}
        pares = list(zip(BEIRA_RETA, BEIRA_RETA[1:]))
        for (k, x, z), (y, a) in sorted(lados.items()):
            mata_s = tiles[z + 1][x] == "T" and (x, z + 1) not in peca                 # o barranco entra na mata (face reta)
            if k in (1, 3) and ((k, x, z + 1) in lados or mata_s):
                ys, as_ = lados.get((k, x, z + 1), (y, 0))
                X = lambda d: x + d if k == 1 else x + 1 - d
                pe = 200 if liga(x, z) else 248          # no pe da tampa segue rocha: a ultima linha da textura e grama (pontinhos)
                for (d0, y0, v0), (d1, y1, v1) in pares:
                    if y + y0 * a >= ys + y0 * as_ and y + y1 * a >= ys + y1 * as_ and (y, a) != (ys, as_):
                        face(parede(x, z), [(X(d0), ys + y0 * as_, z + 1), (X(d1), ys + y1 * as_, z + 1), (X(d1), y + y1 * a, z + 1),
                             (X(d0), y + y0 * a, z + 1)], [(256 * X(d0), pe), (256 * X(d1), pe), (256 * X(d1), v1), (256 * X(d0), v0)],
                             (0, 0, 1), nrm(0, 0.55, 0.83))
            if k == 0:
                for s in (-1, 1):
                    if H[z][x + s] < y and (x + s, z) not in ramp_cells:
                        X = x + (s > 0)
                        for (d0, y0, v0), (d1, y1, v1) in pares:
                            face(parede(x, z), [(X, y, z + 1 - d0), (X, y, z + 1 - d1), (X, y + y1 * a, z + 1 - d1), (X, y + y0 * a, z + 1 - d0)],
                                 [(256 * (z + 1 - d0), 248), (256 * (z + 1 - d1), 248), (256 * (z + 1 - d1), v1), (256 * (z + 1 - d0), v0)],
                                 (s, 0, 0), nrm(0.83 * s, 0.55, 0))

    def canto(tri, x, y, z, a):
        p = [(x + q[0], y + q[1] * a, z + q[2]) for q in tri]
        e, f = [p[1][i] - p[0][i] for i in range(3)], [p[2][i] - p[0][i] for i in range(3)]
        n = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]]
        s = math.sqrt(sum(c * c for c in n)) * (1 if n[1] >= 0 else -1); n = [c / s for c in n]
        face(parede(x, z), p + p[2:], [(q[3], q[4]) for q in tri] + [tri[2][3:]], n, nrm(*(min(c, 0.998) for c in n)))
    portas_boca = {(r[0] + bx + _DESLOC, r[1] + bz + _DESLOC) for k_, r in g.get("mapas", {}).items() for bx, bz in BOCA_CAVERNA.get(k_, ())}
    beiras_oficiais()
    for z in range(GH):
        for x in range(GW):
            for dx, dz in ((1, 0), (0, 1)):
                x2, z2 = x + dx, z + dz
                if x2 > GW - 1 or z2 > GH - 1 or (x, z) in ramp_cells or (x2, z2) in ramp_cells:
                    continue
                a, b = top(x, z), top(x2, z2)
                if a == b:
                    continue
                if (x2, z2) in portas_boca or (x, z) in portas_boca:
                    continue                             # o tile da boca de caverna: a peca dela fecha o fundo
                if ((x, z) if a < b else (x2, z2)) in peca and "~" not in (tiles[z][x], tiles[z2][x2]):
                    continue                             # beiras_oficiais
                wa, wb = tiles[z][x] == "~", tiles[z2][x2] == "~"
                if wa != wb and ((x, z) if wa else (x2, z2)) in ponte:
                    continue
                sem = dx and (((x, z) if wa else (x2, z2))[0] - _DESLOC, z - _DESLOC) in SEM_MARGEM
                if wa != wb and abs(H[z][x] - H[z2][x2]) < 1e-6 and not sem:
                    bank(x, z, dx, dz, water_first=wa, h=H[z][x])
                    continue
                hi, lo = max(a, b), min(a, b)
                if dz:                                   # aresta horizontal em z = z2
                    ez = z2
                    out = 0.67 if a > b else -0.67       # a face avanca para o lado baixo
                    if tiles[z][x] == "~" or tiles[z2][x] == "~":
                        out = 0
                    pts = [(x, lo, ez + out), (x + 1, lo, ez + out), (x + 1, hi, ez), (x, hi, ez)]
                    n = nrm(0, 0.55, 0.83 if a > b else -0.83)
                else:                                    # aresta vertical em x = x2
                    ex = x2
                    # a face lateral avanca 0,5 tile para o lado baixo: vertical, a camera de cima a via de quina, como
                    # uma linha escura solta (auditoria de 25/11); inclinada, aparece como uma faixa estreita de rocha
                    out = 0.5 if a > b else -0.5
                    if tiles[z][x] == "~" or tiles[z][x2] == "~":
                        out = 0
                    pts = [(ex + out, lo, z + 1), (ex + out, lo, z), (ex, hi, z), (ex, hi, z + 1)]
                    n = nrm(0.83 if a > b else -0.83, 0.55, 0)
                    if a < b:
                        pts = pts[::-1]
                # face de pedra solta (R no lado alto): sem a faixa de grama do alto da textura (v 64), o topo e rocha
                alto = tiles[z][x] if a > b else tiles[z2][x2]
                vt = 64 if alto == "R" else 8
                uvs = [(256 * (p[0] + p[2]), 248 if p[1] == lo else vt) for p in pts]
                if dz and a < b:
                    pts, uvs = pts[::-1], uvs[::-1]
                m.quad("wall01_g", [(p[0], p[1], p[2], u, v) for p, (u, v) in zip(pts, uvs)], n)
    # (21/12, pedido do diretor: "corners separados") quina externa de patamar: a face leste/oeste avanca 0,5 tile e a
    # norte/sul 0,67 para o lado baixo, e as duas terminavam na quina sem se tocar; no pe ficava um vao triangular com o
    # chao de baixo aparecendo entre elas. A peca de quina liga a aresta de cima (a quina do patamar) aos dois pes, como
    # um chanfro de rocha, com a mesma textura e o mesmo u das faces
    rampa_de = {(x, zz): (z0, z1, hn, hs) for x, z0, z1, hn, hs in ramps for zz in range(z0, z1)}

    def rampa_borda(x, z, zz):
        """Altura da superficie da rampa do tile (x, z) na linha de tile zz (borda entre linhas)."""
        z0, z1, hn, hs = rampa_de[(x, z)]
        return hn + (hs - hn) * (min(max(zz, z0), z1) - z0) / (z1 - z0)

    def wall_tri(P, Q, R, sx, sz, lo=None, vt=8):
        u = [Q[i] - P[i] for i in range(3)]; w = [R[i] - P[i] for i in range(3)]
        nn = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
        if nn[0] * sx + nn[1] + nn[2] * sz < 0:
            Q, R = R, Q
        hi = P[1]
        uv = lambda p, hi: (256 * (p[0] + p[2]), (vt if p[1] == hi else 248) if lo is None else (248 if p[1] <= lo + 1e-6 else vt))
        # normal das quinas como as do HGSS (Route 46: +-0,46 0,76 +-0,46): com 0,6/0,55/0,6 a peca ficava mais
        # escura que as duas faces que ela liga, uma mancha oliva na quina (23/12)
        m.quad("wall01_g", [(*p, *uv(p, hi)) for p in (P, Q, R, R)], nrm(0.46 * sx, 0.76, 0.46 * sz))
    for z in range(GH):
        for x in range(GW):
            if (x, z) in ramp_cells or tiles[z][x] == "~":
                continue
            hi = top(x, z)
            for sx, sz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                xa, za, xd = x + sx, z + sz, None
                if not (0 <= xa < GW and 0 <= za < GH):
                    continue
                viz = [(xa, z), (x, za), (xa, za)]
                if any(tiles[c[1]][c[0]] == "~" for c in viz) or (x, za) in ramp_cells or (xa, za) in ramp_cells:
                    continue
                cx, cz = x + (1 if sx > 0 else 0), z + (1 if sz > 0 else 0)
                # (22/12) o vizinho do lado pode ser rampa (patamar ao lado da escada): a altura dele e a da beira da
                # rampa na quina, e a quina fecha o pe da face sul com o da face lateral da rampa
                lox = rampa_borda(xa, z, cz) if (xa, z) in ramp_cells else top(xa, z)
                loz, lod = top(x, za), top(xa, za)
                if not (lox < hi and loz < hi and lod < hi):
                    continue
                if (xa, za) in peca and (xa, z) not in ramp_cells or tiles[za][xa] == "e" and {(xa, z), (x, za)} <= peca:
                    continue                             # beiras_oficiais
                T = (cx, hi, cz)
                A = (cx + 0.5 * sx * min(1.0, hi - lox), lox, cz)   # pe da face leste/oeste (ou do lado da rampa)
                B = (cx, loz, cz + 0.67 * sz)              # pe da face norte/sul
                C = (cx + 0.5 * sx, min(lox, loz, lod), cz + 0.67 * sz)
                vt = 64 if tiles[z][x] == "R" else 8
                wall_tri(T, A, C, sx, sz, vt=vt)
                wall_tri(T, C, B, sx, sz, vt=vt)
    # (23/12, Liga: "emendas entre penhascos de alturas diferentes") face leste/oeste que muda de altura de uma linha para
    # a outra (o pe desce um nivel, ou o alto sobe um nivel, do mesmo lado): cada linha tem a sua inclinacao (o pe sempre
    # a 0,5 tile) e, na borda entre as duas, ficava um vao triangular por onde aparecia o chao de tras e o fundo preto (uma
    # fenda escura na parede). A peca fecha o vao no plano da borda, virada para o sul (a camera so ve esse lado); quando
    # a linha de baixo e que tem mais rocha, o vao fica virado para o norte e nao aparece
    for z in range(GH - 1):
        for x2 in range(1, GW):
            x, zs = x2 - 1, z + 1
            cel = ((x, z), (x2, z), (x, zs), (x2, zs))
            if any(c in ramp_cells or tiles[c[1]][c[0]] == "~" for c in cel):
                continue
            aN, bN, aS, bS = (top(*c) for c in cel)
            if any(c in peca for c in cel):
                continue                                 # beiras_oficiais
            if aN == bN or aS == bS or (aN > bN) != (aS > bS):
                continue
            hiN, loN, hiS, loS = max(aN, bN), min(aN, bN), max(aS, bS), min(aS, bS)
            out = 0.5 if aN > bN else -0.5
            sx = 1 if out > 0 else -1
            if hiN == hiS and loN > loS:
                wall_tri((x2, hiN, zs), (x2 + out, loN, zs), (x2 + out, loS, zs), sx, 1, loN)
            elif loN == loS and hiN > hiS:
                wall_tri((x2, hiN, zs), (x2, hiS, zs), (x2 + out, loN, zs), sx, 1, loN)
    emit_banks()
    # ressaltos (v: pulo so para o sul, 0x3B) com a peca oficial (24/12: era uma faixa da pedra do barranco, "so aparece
    # uma linha"): mureta allpeak_p no corpo e allpeak nas duas pontas, chapada 0,06 acima do chao, como nos 450 ressaltos
    # para o sul do HeartGold (pontas em g(1315,45) e g(1319,45); a do oeste e a do leste espelhada)
    for z in range(GH):
        for x in range(GW):
            if tiles[z][x] == "v":
                h = H[z][x] + 0.06
                o, l = x > 0 and tiles[z][x - 1] == "v", x + 1 < GW and tiles[z][x + 1] == "v"
                if o and l:
                    mat, u0, u1, v0, v1 = "allpeak_p", 256 * x, 256 * (x + 1), 7, 246
                else:
                    mat, u0, u1, v0, v1 = "allpeak", 504 if l else 248, 248 if l else 504, 264, 504
                m.quad(mat, [(x, h, z + 1, u0, v1), (x + 1, h, z + 1, u1, v1), (x + 1, h, z, u1, v0), (x, h, z, u0, v0)])
    # lados das rampas (o desnivel entre a rampa e os vizinhos de fora), linha a linha da rampa: antes so a 1a linha
    # contava, e o vizinho mais baixo do meio ou do pe da rampa ficava com um vao preto vertical ao lado do caminho
    # (21/12). O pe do lado avanca 0,5 tile para fora, como as faces leste/oeste dos penhascos (vertical, a camera o via
    # de quina, como uma linha preta solta)
    for x, z0, z1, hn, hs in ramps:
        if (x, z0) in esc_cells:                         # escada: os meio-fios fecham os lados
            continue
        borda = lambda zz: hn + (hs - hn) * (zz - z0) / (z1 - z0)
        for xs, nb in ((x, x - 1), (x + 1, x + 1)):
            if not 0 <= nb < GW:
                continue
            sx = -1 if xs == x else 1
            for zz in range(z0, z1):
                if (nb, zz) in ramp_cells:
                    continue
                agua = tiles[zz][nb] == "~"
                base = H[zz][nb] - (0.5 if agua else 0)
                b0, b1 = min(base, borda(zz)), min(base, borda(zz + 1))
                # o pe de cada lado avanca na proporcao do desnivel naquele ponto (0,5 tile por tile de altura, como as
                # faces leste/oeste dos penhascos): onde a rampa encosta na altura do vizinho a face some em ponta, sem
                # deixar lasca deitada no chao (22/12)
                if not agua and (b0 < base or b1 < base):
                    # vizinho MAIS ALTO que a rampa (a beira ao lado da descida): a face desce da beira ate a rampa
                    i0, i1 = -0.5 * sx * min(1.0, base - b0), -0.5 * sx * min(1.0, base - b1)
                    lb = max(b for b in (b0, b1) if b < base)
                    if b0 < base:
                        wall_tri((xs, base, zz), (xs + i0, b0, zz), (xs + i1, b1, zz + 1), -sx, 0, lb)
                    if b1 < base:
                        wall_tri((xs, base, zz + 1), (xs, base, zz), (xs + i1, b1, zz + 1), -sx, 0, lb)
                t0, t1 = max(base, borda(zz)), max(base, borda(zz + 1))
                if t0 <= base and t1 <= base:
                    continue
                f = 0 if agua else 0.5 * sx
                o0, o1 = f * min(1.0, t0 - base), f * min(1.0, t1 - base)
                if t0 > base:
                    wall_tri((xs, t0, zz), (xs + o0, base, zz), (xs + o1, base, zz + 1), sx, 0, base)
                if t1 > base:
                    wall_tri((xs, t1, zz + 1), (xs, t0, zz), (xs + o1, base, zz + 1), sx, 0, base)
    # bordas do caminho como no HGSS (road01_r): faixa de 1 tile no lado da grama, u 250 junto ao caminho -> 6 na grama,
    # v ao longo da borda; canto externo (caminho so na diagonal) com a outra metade da textura (u, v 259..505)
    road = {(x, z) for z in range(GH) for x in range(GW) if (tiles[z][x] == "=" or tiles[z][x] in "BSD#" and
            piso(x, z) == "road01" or (x, z) in piso_cam) and (x, z) not in ramp_cells}
    road_strips = []
    # tiles de grama que recebem a borda: grama, flores, mato alto, arvore, cerca, ressalto, bloqueado (a borda fica
    # por baixo das flores, do mato e das arvores; sem ela o caminho terminava num corte reto junto a esses tiles)
    # (20/12, V03/V07 do diretor) e a planta de construcao com chao de grama ('B'): o caminho que encostava na frente
    # ou no canto de uma casa acabava num corte reto, e a porta (chao de terra) saia como um quadrado de terra na grama
    soft = {".", "f", "g", "h", "e", "T", "c", "v", "#", "S", "B"}
    def ccw(q):                                  # mesmo sentido dos quads do HGSS (area com sinal negativa em x-z)
        a = sum(q[i][0] * q[(i + 1) % 4][2] - q[(i + 1) % 4][0] * q[i][2] for i in range(4))
        return q if a < 0 else q[::-1]

    def clip(poly, f):
        """Sutherland-Hodgman: parte do poligono convexo (pontos (a, d)) onde f(p) >= 0."""
        out = []
        for i, P in enumerate(poly):
            Q = poly[(i + 1) % len(poly)]
            fp, fq = f(P), f(Q)
            if fp >= 0:
                out.append(P)
            if (fp >= 0) != (fq >= 0):
                t = fp / (fp - fq)
                out.append((P[0] + (Q[0] - P[0]) * t, P[1] + (Q[1] - P[1]) * t))
        return out
    # direcao do caminho -> (ponto de mundo a partir de (a ao longo da borda, d para dentro da grama), sinal do v,
    # coordenada de mundo que vai no v); mesmos sentidos de v das faixas retas abaixo (como na Route 29)
    SIDES = {(0, -1): (lambda x, z, a, d: (x + a, z + d), 256, "x"), (0, 1): (lambda x, z, a, d: (x + a, z + 1 - d), -256, "x"),
             (-1, 0): (lambda x, z, a, d: (x + d, z + a), -256, "z"), (1, 0): (lambda x, z, a, d: (x + 1 - d, z + a), 256, "z")}
    # vizinhos ao longo da borda: para (0,-1) [caminho ao norte], a = 0 e o lado oeste e a = 1 o leste
    ALONG = {(0, -1): ((-1, 0), (1, 0)), (0, 1): ((-1, 0), (1, 0)), (-1, 0): ((0, -1), (0, 1)), (1, 0): ((0, -1), (0, 1))}
    for z in range(GH):
        for x in range(GW):
            if (x, z) in road or tiles[z][x] not in soft or (x, z) in ramp_cells:
                continue
            h = H[z][x] + 0.008
            same = lambda xx, zz: (xx, zz) in road and H[zz][xx] == H[z][x]
            dirs = [d for d in ((0, -1), (0, 1), (-1, 0), (1, 0)) if same(x + d[0], z + d[1])]
            # (20/12, V01 do diretor) caminho so na diagonal, do lado oposto ao das bordas retas: a ponta de uma ilha
            # de caminho ou de um trecho que termina em quina. Sem a peca de canto, o tile so recebia a faixa reta e a
            # quina do caminho saia como um recorte quadrado de grama
            diag = [(sx, sz) for sx, sz in ((1, -1), (1, 1), (-1, -1), (-1, 1))
                    if same(x + sx, z + sz) and not same(x + sx, z) and not same(x, z + sz)]

            def quina(sx, sz):
                """Peca de canto (caminho so na diagonal) num quarto do tile, junto da quina; as faixas retas do tile
                contornam esse quarto (nao se sobrepoem a ela)."""
                nx, nz = x + (1 if sx > 0 else 0), z + (1 if sz > 0 else 0)
                mx, mz = nx - 0.5 * sx, nz - 0.5 * sz
                q = [(nx, h, nz, 259, 259), (mx, h, nz, 259, 383.5), (mx, h, mz, 382, 383.5), (nx, h, mz, 382, 259)]
                m.quad("areia_r" if de_areia(x + sx, z + sz) else "road01_r", ccw(q))
            if diag and (dirs or len(diag) > 1):
                for sx, sz in diag:
                    quina(sx, sz)
            if len(dirs) == 1 and not diag:              # borda reta: faixa de 1 tile (juntada com as vizinhas abaixo)
                dx, dz = dirs[0]
                if dz:
                    zi, zo = (z, z + 1) if dz < 0 else (z + 1, z)
                    road_strips.append(("h", zi, zo, x, 256 if dz < 0 else -256, h, de_areia(x, z + dz)))
                else:
                    xi, xo = (x, x + 1) if dx < 0 else (x + 1, x)
                    road_strips.append(("v", xi, xo, z, 256 if dx > 0 else -256, h, de_areia(x + dx, z)))
                continue
            if dirs:
                # canto concavo (caminho em dois lados vizinhos) e grama entre dois caminhos: cada borda vira um
                # poligono cortado em meia-esquadria na diagonal (cantos) ou na metade do tile (lados opostos); antes
                # as duas faixas inteiras se sobrepunham e o canto ficava com um quadrado escuro
                for d in dirs:
                    f, sv, axis = SIDES[d]
                    depth = 0.5 if (-d[0], -d[1]) in dirs else 1.0
                    poly = [(0, 0), (1, 0), (1, depth), (0, depth)]
                    lo, hi = ALONG[d]
                    if lo in dirs:
                        poly = clip(poly, lambda p: p[0] - p[1])
                    if hi in dirs:
                        poly = clip(poly, lambda p: (1 - p[0]) - p[1])
                    pecas = [poly]
                    for sx, sz in diag:                  # a faixa contorna o quarto da peca de canto (forma de L)
                        mx = x + (1 if sx > 0 else 0) - 0.5 * sx
                        mz = z + (1 if sz > 0 else 0) - 0.5 * sz
                        gx = lambda p, f=f, mx=mx, sx=sx: sx * (mx - f(x, z, *p)[0])
                        gz = lambda p, f=f, mz=mz, sz=sz: sz * (mz - f(x, z, *p)[1])
                        pecas = [r for pc in pecas for r in (clip(pc, gx), clip(clip(pc, lambda p, gx=gx: -gx(p)), gz))]
                    for poly in pecas:
                        if len(poly) < 3:
                            continue
                        pts = []
                        for aa, dd in poly:
                            wx, wz = f(x, z, aa, dd)
                            pts.append((wx, h, wz, 250 - 244 * dd, sv * (wx if axis == "x" else wz)))
                        area = sum(pts[i][0] * pts[i - 1][2] - pts[i - 1][0] * pts[i][2] for i in range(len(pts)))
                        if abs(area) < 1e-6:
                            continue
                        for k in range(1, len(pts) - 1):     # leque de triangulos (quad com o ultimo vertice repetido)
                            m.quad("areia_r" if de_areia(x + d[0], z + d[1]) else "road01_r", ccw([pts[0], pts[k], pts[k + 1], pts[k + 1]]))
                continue
            if len(diag) > 1:                            # caminho em duas ou mais diagonais: um quarto de tile cada
                continue
            for sx, sz in ((1, -1), (1, 1), (-1, -1), (-1, 1)):
                if same(x + sx, z + sz):
                    nx, nz = x + (1 if sx > 0 else 0), z + (1 if sz > 0 else 0)
                    fx, fz = x + (0 if sx > 0 else 1), z + (0 if sz > 0 else 1)
                    q = [(nx, h, nz, 259, 259), (fx, h, nz, 259, 508), (fx, h, fz, 505, 508), (nx, h, fz, 505, 259)]
                    m.quad("areia_r" if de_areia(x + sx, z + sz) else "road01_r", ccw(q))
                    break
    # faixas retas seguidas da borda do caminho viram uma so (ate MAXQ tiles, sem cruzar divisa de bloco)
    runs = []
    for o, inner, outer, a, sv, h, ar in sorted(road_strips):
        if runs and runs[-1][:3] == [o, inner, outer] and runs[-1][4:] == [sv, h, ar] and runs[-1][3][1] == a \
                and runs[-1][3][1] - runs[-1][3][0] < MAXQ and a % 32:
            runs[-1][3][1] = a + 1
        else:
            runs.append([o, inner, outer, [a, a + 1], sv, h, ar])
    for o, inner, outer, (a0, a1), sv, h, ar in runs:
        if o == "h":
            q = [(a1, h, outer, 6, sv * a1), (a1, h, inner, 250, sv * a1), (a0, h, inner, 250, sv * a0), (a0, h, outer, 6, sv * a0)]
        else:
            q = [(outer, h, a1, 6, sv * a1), (inner, h, a1, 250, sv * a1), (inner, h, a0, 250, sv * a0), (outer, h, a0, 6, sv * a0)]
        m.quad("areia_r" if ar else "road01_r", ccw(q))
    # mato alto e flores por cima da grama
    # cercas como as de New Bark (fence_b): trecho horizontal = quad inclinado na linha (y +0,02 -> +0,73, recua 0,71),
    # u 128 + 256 por tile; trecho vertical = faixa plana de 0,5 a +0,38, ligando as linhas, u 256 por tile, v 448 -> 320
    fence = {(x, z) for z in range(GH) for x in range(GW) if tiles[z][x] == "c"}
    for x, z in guarda:                                  # guarda-corpo: 3 mouroes sobre a viga, a partir da cerca da margem
        assert (x, z - 1) in fence or (x, z + 1) in fence, ("guarda-corpo sem cerca na margem", x, z)
        h = H[z][x] + 0.38 + PONTE_Y
        xa = x if (x + 1, z) in ponte else x + 0.5
        za, zb = (z - 0.62, z + 0.88) if (x, z - 1) in fence else (z - 0.12, z + 1.38)
        m.quad("fence_b", ccw([(xa, h, zb, 384, 448), (xa + 0.5, h, zb, 384, 320), (xa + 0.5, h, za, 0, 320), (xa, h, za, 0, 448)]))
    for z in range(GH):
        x = 0
        while x < GW:
            if (x, z) in fence and ((x + 1, z) in fence or (x - 1, z) not in fence and (x, z - 1) not in fence and (x, z + 1) not in fence):
                x0 = x
                while x < GW and (x, z) in fence:
                    x += 1
                if x - x0 >= 2 or not any((x0, z + d) in fence for d in (-1, 1)):
                    h = H[z][x0]
                    # (23/12) partida nas divisas de bloco: a fileira de 66 tiles de Voltara (188-253, linhas 40 e 42)
                    # era um quad so, guardado no bloco do meio, e sumia quando esse bloco nao estava carregado
                    # na ponte a cerca da margem para na viga (meio tile), onde comeca o guarda-corpo
                    na_ponte = lambda c: (c, z - 1) in guarda or (c, z + 1) in guarda
                    xa = x0 + 0.5 if na_ponte(x0) else x0
                    xf = x - 0.5 if na_ponte(x - 1) else x
                    while xa < xf:
                        xb = min(xf, (int(xa) // 32 + 1) * 32)
                        ua, ub = 128 + 256 * (xa - x0), 128 + 256 * (xb - x0)
                        m.quad("fence_b", [(xa, h + 0.02, z + 0.73, ua, 256), (xb, h + 0.02, z + 0.73, ub, 256),
                                           (xb, h + 0.73, z + 0.02, ub, 0), (xa, h + 0.73, z + 0.02, ua, 0)])
                        xa = xb
            else:
                x += 1
    for x in range(GW):
        z = 0
        while z < GH:
            if (x, z) in fence and (x, z + 1) in fence:
                z0 = z
                while z < GH and (x, z) in fence:
                    z += 1
                h = H[z0][x]
                # ponta solta ao sul: mais um mourao (a cerca parava em 0,38 e o ultimo tile bloqueava sem nada desenhado)
                solta = oficial(x, z - 1) and not {(x - 1, z - 1), (x + 1, z - 1)} & fence
                zf = z - 1 + (0.88 if solta else 0.38)
                uf = 256 * (z - 1 - z0) + (128 if solta else 0)
                q = [(x, h + 0.38, zf, uf, 448), (x + 0.5, h + 0.38, zf, uf, 320),
                     (x + 0.5, h + 0.38, z0 + 0.38, 0, 320), (x, h + 0.38, z0 + 0.38, 0, 448)]
                m.quad("fence_b", ccw(q))
            else:
                z += 1
    mato_alto(m, tiles, H, top, ramp_cells)
    for c, mat, dy, uv0 in (("f", "flower01", 0.06, (-23296, -768)),
                            ("g", "flower02", 0.06, (-23296, -768)), ("h", "flower03", 0.06, (-23296, -768))):
        cells = {(x, z) for z in range(GH) for x in range(GW) if tiles[z][x] == c}
        for hz in sorted({H[z][x] for x, z in cells}):
            for r in rects({(x, z) for x, z in cells if H[z][x] == hz}):
                m.flat(mat, r, hz + dy, uv0)
    # arvores: os tiles T sao cobertos por arvores de 2x2 a partir do canto noroeste de cada uma (varredura linha a
    # linha); cada arvore e um quad inclinado como os do HGSS (3,08 tiles de altura, recua 2,54). Geometria e UV
    # medidas na Route 29 (bloco 2, auditoria de 25/11):
    #  - tree01 (textura tree01gs, 64x64, UMA arvore inteira): quad de 4 tiles de largura centrado na arvore, u 0-1024;
    #  - tree01_re (textura que repete, uma arvore a cada 2 tiles): fileira de arvores lado a lado, u 512 por arvore.
    # (Antes: par = tree01 inteiro em 4 tiles, arvore so = u 384-896 em 2 tiles, que mostrava meia arvore cortada, e
    #  coluna de 1 tile = fatia do meio da textura: as arvores "cortadas" e as fatias verticais da auditoria.)
    trees = {(x, z) for z in range(GH) for x in range(GW) if tiles[z][x] == "T"}
    done, blocks = set(), []
    for z in range(GH):
        for x in range(GW):
            if (x, z) in trees and (x, z) not in done:
                w = 2 if (x + 1, z) in trees and (x + 1, z) not in done and (x - _DESLOC, z - _DESLOC) not in QUEBRA_DE_MATA else 1
                h = 2 if all((x + i, z + 1) in trees and (x + i, z + 1) not in done for i in range(w)) else 1
                for i in range(w):
                    for j in range(h):
                        done.add((x + i, z + j))
                blocks.append((x, z, w, h))
    rows = {}

    def tree_quad(mat, xa, xb, ua, ub, z, h, x_alt, k=1.0, dz=0.0):
        hz = H[min(z + h - 1, GH - 1)][min(max(int(x_alt), 0), GW - 1)]
        zb = z + h + dz
        m.quad(mat, [(xa, hz, zb + 0.62 * k, ua, 1024), (xb, hz, zb + 0.62 * k, ub, 1024),
                     (xb, hz + 3.08 * k, zb - 1.92 * k, ub, 0), (xa, hz + 3.08 * k, zb - 1.92 * k, ua, 0)], 0x18b51800)
    for x, z, w, h in blocks:
        if w == 2 and h == 2:
            rows.setdefault((z, h), []).append((x, w))
        else:
            # sobra de 1 tile de largura ou de altura: no GBA sao os arbustos de 1 tile (cercas vivas em volta das
            # casas, beiras de floresta impares). Arbusto = a arvore inteira em meia escala, um por tile; em tamanho
            # cheio, a arvore de 4 tiles cobria o telhado das construcoes vizinhas
            for i in range(w):
                for j in range(h):
                    tree_quad("tree01", x + i - 0.5, x + i + 1.5, 0, 1024, z + j, 1, x + i, 0.5)
    # (23/12, diretor: "rebarbas das arvores") fileira de arvores 2x2: as duas PONTAS sao a arvore inteira (tree01, o
    # lado redondo da copa), um pouco a frente (dz) para cobrir o corte reto da faixa; o miolo e a faixa tree01_re (ate
    # 4 arvores por quad, como na Route 29). Antes a fileira inteira era faixa e as duas pontas terminavam num corte
    # vertical com uma fatia da arvore vizinha (a textura repete). A fileira se parte no degrau (cada arvore na altura
    # do seu tile) e cada parte ganha as suas pontas
    # pedras soltas (rock01 / sea_rock do HGSS, blocos 14, 87, 88, 94, 145 e 157): quad inclinado a 45 graus como os do
    # HGSS, textura inteira (u, v 0-512). Grande: 2 tiles de largura, 1,414 de altura, pe em z + 1,707 e 0,043 acima do
    # chao (ou da agua); pequena: a mesma em meia escala, 1 tile, pe em z + 0,854 e 0,021 acima do chao
    for x, z, tam, mat in rochas:
        s_ = 0.7071 * tam
        y0 = top(x, z) + 0.0215 * tam
        zb = z + 0.5 * tam + 0.5 * s_
        m.quad(mat, [(x, y0, zb, 0, 512), (x + tam, y0, zb, 512, 512), (x + tam, y0 + s_, zb - s_, 512, 0),
                     (x, y0 + s_, zb - s_, 0, 0)], 0x16a5a800)
    for (z, h), items in rows.items():
        items.sort()
        i = 0
        while i < len(items):
            x0, w = items[i]
            alt0 = H[min(z + h - 1, GH - 1)][x0]
            k = i
            if w == 2:
                while k + 1 < len(items) and items[k + 1] == (items[k][0] + 2, 2) and \
                        H[min(z + h - 1, GH - 1)][items[k + 1][0]] == alt0:
                    k += 1
            n = k - i + 1
            if n == 1:
                tree_quad("tree01", x0 - 1, x0 + 3, 0, 1024, z, h, x0)     # arvore 2x2 sozinha: a arvore inteira
            else:
                xl = x0 + 2 * (n - 1)
                xs = x0 + 2
                while xs < xl:                           # miolo: faixa em pedacos de ate 4 arvores
                    c = min(4, (xl - xs) // 2)
                    tree_quad("tree01_re", xs, xs + 2 * c, 0, 512 * c, z, h, xs)
                    xs += 2 * c
                tree_quad("tree01", x0 - 1, x0 + 3, 0, 1024, z, h, x0, dz=0.02)
                tree_quad("tree01", xl - 1, xl + 3, 0, 1024, z, h, xl, dz=0.04)
            i = k + 1
    return m, H_real, ramps


def build_bdhc(g, H, ramps):
    g = setas(g)
    ramp_cells = {(x, z) for x, z0, z1, _, _ in ramps for z in range(z0, z1)}
    plates = []
    groups = {}
    for z in range(GH):
        for x in range(GW):
            if (x, z) not in ramp_cells:
                groups.setdefault(H[z][x], set()).add((x, z))
    for h, cells in sorted(groups.items()):
        left = set(cells)
        for z in range(GH):
            for x in range(GW):
                if (x, z) not in left:
                    continue
                w = 1
                while (x + w, z) in left:
                    w += 1
                hh = 1
                while all((x + i, z + hh) in left for i in range(w)):
                    hh += 1
                for i in range(w):
                    for j in range(hh):
                        left.discard((x + i, z + j))
                plates.append((x, z, x + w, z + hh, h, h, None))
    # rampas vizinhas na mesma faixa de z viram uma placa so
    by_span = {}
    for x, z0, z1, hn, hs in ramps:
        by_span.setdefault((z0, z1, hn, hs), []).append(x)
    for (z0, z1, hn, hs), xs in by_span.items():
        xs.sort()
        start = prev = xs[0]
        for xv in xs[1:] + [None]:
            if xv is not None and xv == prev + 1:
                prev = xv; continue
            plates.append((start, z0, prev + 1, z1, hn, hs, "z"))
            if xv is not None:
                start = prev = xv
    return bdhc.build(plates)


# (21/12) bordas de penhasco que o GBA fecha pela elevacao (passo entre elevacoes diferentes) e o DS nao: o tile continua
# andavel e ganha o comportamento de bloqueio numa direcao (0x30 leste, 0x31 oeste, 0x32 norte, 0x33 sul), como as
# cercas e beiradas do HGSS; o desenho nao muda
# (quina do patamar: duas direcoes, 0x34 norte+leste, 0x35 norte+oeste, 0x36 sul+leste, 0x37 sul+oeste)
BORDA = {"L": 0x30, "O": 0x31, "N": 0x32, "S": 0x33, "NL": 0x34, "NO": 0x35, "SL": 0x36, "SO": 0x37}


# (23/12) saida para quem tem save num tile que passou a bloquear (atras de predio): o tile continua bloqueado, com o
# comportamento de ressalto (0x38-0x3B, o pulo do HGSS) na direcao de fora. So pula quem esta do lado de dentro; de fora
# e parede. Ver saidas_de_save no gba2grade.py
SAIDA_SAVE = {"PL": 0x8038, "PO": 0x8039, "PN": 0x803A, "PS": 0x803B}


def perms(g):
    p = [PERM.get(g["tiles"][z][x], 0) for z in range(GH) for x in range(GW)]
    for x, z, d in g.get("bordas", ()):
        if 0 <= x < GW and 0 <= z < GH:
            if d in SAIDA_SAVE:                          # saida de mao unica para save antigo em tile que passou a bloquear
                assert p[z * GW + x] == 0x8000, ("saida de save fora de tile bloqueado", x, z, hex(p[z * GW + x]))
                p[z * GW + x] = SAIDA_SAVE[d]
                continue
            assert p[z * GW + x] in (0, 0x0002), ("borda em tile bloqueado ou especial", x, z, hex(p[z * GW + x]))
            p[z * GW + x] = BORDA[d]
    return p


def gerar(block, blocos, arquivo):
    g = load(arquivo)
    ld = Land(block)
    mesh, H, ramps = build_mesh(g)
    donors = [Land(blocos[d]).rest[:Land(blocos[d]).sizes[2]] for d in g["doadores"]]
    assert set(mesh.quads) <= set(ORDER), set(mesh.quads) - set(ORDER)
    model = compose(ld.rest[:ld.sizes[2]], donors, [(n, mesh.dl(n)) for n in ORDER if n in mesh.quads])
    heights_b = build_bdhc(g, H, ramps).pack()
    ld.perms = perms(g)
    ld.objs = [Land.obj(mdl, x, z, H[int(z)][int(x)] + dy) for mdl, x, z, dy in g["objetos"]]
    ld.sizes[2], ld.sizes[3] = len(model), len(heights_b)
    ld.rest = model + heights_b
    return ld.pack()


if __name__ == "__main__":
    g = load(sys.argv[1])
    for z in range(GH):
        print("".join({0x8000: "#", 0x0002: "e", 0x0015: "~", 0: "."}[v] for v in perms(g)[z * 32:z * 32 + 32]))
