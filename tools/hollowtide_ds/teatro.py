#!/usr/bin/env python3
"""Teatro dos Ecos (ginasio do Jay, MAP_T26GYM0101, matriz 91): a sala em 4 estados, gerada das ROMs no build.

Base: o teatro de danca de Ecruteak (bloco 228, conjunto de texturas 61), que NAO muda: o resultado vai para o bloco, o
conjunto de texturas, a lista de modelos e a area que so o ginasio do Jay usa (bloco 253, conjunto 32, lista 30).
 - 253 = nenhuma luz; N = 1 (Drifloon); N+1 = 2 (+ Misdreavus); N+2 = 3 (+ Dusclops) com a cortina aberta
   (N = primeiro indice livre de a/0/6/5, depois das comportas do Nevard)
 - a troca e a das comportas (gancho HT_MapMatrix_Load, src/ht_matrix.c): flags em teatro.json
Pecas: cortina, lampada de palco e poca de luz do Platinum EUA (HT_PLATINUM_ROM ou ../platinum/platinum_us.nds ao lado
da pasta da ROM do HeartGold); sem ela, as do HeartGold (pano vermelho do Pokeathlon e lanterna do teatro, sem poca de luz: so o facho).
Figuras: o quadro de frente dos bonecos que seguem (data/graphics/sprites do hg-engine), como cor e como sombra.
Camera 15 (a do teatro, em headers.json): ortografica, 49,9 graus, centro 46 unidades ao norte do jogador.
Uso: teatro.py ROM_ALVO ROM_ORIGINAL HG_ENGINE teatro.json [--platinum ARQ]"""
import json, math, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import ndspy.narc, ndspy.rom
from PIL import Image
import nsbmd, nsbtx
from land_data import Land
import comportas

ANG = math.radians(0x237E * 360 / 65536)          # inclinacao da camera 15
UP = (0.0, math.cos(ANG), -math.sin(ANG))          # "para cima" na tela, no mundo (as figuras ficam de frente)
XS = {"esq": 4.5, "meio": 7.5, "dir": 10.5}
FIGURAS = {"dir": "drifloon", "esq": "misdreavus", "meio": "dusclops"}
ORDEM = ("dir", "esq", "meio")                    # ordem do cartaz
Y_PALCO, Z_FIG, Z_CORTINA, TOPO_CORTINA = 2.0, 7.75, 5.9, 5.0
ESCURO = {"plateia": (.40, .38, .56), "palco": (.58, .50, .68)}
MESAS = (-3.0, 0.0, 3.0)                          # deslocamentos da mesinha original (x 6..8, linha 10)


def narc(rom, p):
    return ndspy.narc.NARC(rom.getFileByName(p)).files


# --- texturas ---------------------------------------------------------------------------------------------------
class Tex:
    """textura pronta para o conjunto: nome, parametros (sem o endereco), pixels, paleta, nome da paleta"""
    def __init__(self, nome, params, dados, pal, z=0):
        self.nome, self.params, self.dados, self.pal, self.z = nome, params & ~0xFFFF, bytes(dados), bytes(pal), z
        self.w, self.h = 8 << ((params >> 20) & 7), 8 << ((params >> 23) & 7)


def achar(sets, nome, novo=None, paleta=None):
    for f in sets:
        try:
            _, t = nsbtx.parse_file(bytes(f))
        except Exception:
            continue
        if t and nome in dict(t.tex):
            params, _, dados = t.tex_bytes(nome)
            pals = [p for p, _ in t.pal]
            pn = paleta or next((p for p in (nome + "_pl", nome) if p in pals), None) or \
                next(p for p in pals if p.startswith(nome))
            return Tex(novo or nome, params, dados, t.pal_bytes(pn), dict(t.pal)[pn][1])
    raise KeyError(nome)


def recolorir(pal, f):
    out = bytearray()
    for (c,) in struct.iter_unpack("<H", pal):
        r, g, b = (c & 31), (c >> 5 & 31), (c >> 10 & 31)
        r, g, b = f(r, g, b)
        out += struct.pack("<H", min(31, int(r)) | min(31, int(g)) << 5 | min(31, int(b)) << 10)
    return bytes(out)


def vinho(r, g, b):
    """cor aprovada (diretor, 28/12): pano vinho, barra dourada"""
    lum = .3 * r + .59 * g + .11 * b
    if b > r + 2:
        return lum * 1.35, lum * 1.0, lum * .25
    return lum * .85, lum * .14, lum * .20


def figura(hg, especie, sombra):
    im = Image.open(os.path.join(hg, "data/graphics/sprites", especie, "overworld.png"))
    assert im.mode == "P" and im.width == 32, especie
    px = np.array(im.crop((0, 64, 32, 96)), np.uint8).reshape(-1)        # quadro 2 = de frente
    assert px[0] == 0 and px.max() < 16
    dados = (px[0::2] | (px[1::2] << 4)).tobytes()
    p = im.getpalette()[:48]
    pal = b"".join(struct.pack("<H", (p[i] >> 3) | (p[i + 1] >> 3) << 5 | (p[i + 2] >> 3) << 10) for i in range(0, 48, 3))
    nome = ("ht_s_" if sombra else "ht_f_") + especie[:8]
    if sombra:
        pal = struct.pack("<16H", *([0] + [1 | 0 << 5 | 2 << 10] * 15))
    return Tex(nome, (1 << 29) | (2 << 20) | (2 << 23) | (3 << 26), dados, pal)


def pecas(orig, hg, platinum):
    """Texturas novas por papel."""
    hgsets = narc(orig, "a/0/4/4")
    t = {}
    if platinum:
        pt = narc(platinum, "fielddata/areadata/area_map_tex/map_tex_set.narc")
        for papel, nome in (("cortina", "cont_53"), ("dobra", "cont_07")):
            t[papel] = achar(pt, nome, "ht_" + papel)
            t[papel].pal = recolorir(t[papel].pal, vinho)
        t["lampada"] = achar(pt, "cont_28", "ht_lampada")
        t["poca"] = achar(pt, "light", "ht_poca")
    else:
        t["cortina"] = achar(hgsets, "p_room_nuno2", "ht_cortina")
        t["cortina"].pal = recolorir(t["cortina"].pal, lambda r, g, b: (r * .55, g * .14, b * .2))
        t["dobra"] = achar(hgsets, "p_room_nuno2", "ht_dobra")
        t["dobra"].pal = recolorir(t["dobra"].pal, lambda r, g, b: (r * .38, g * .09, b * .13))
        t["lampada"] = achar(hgsets[61:62], "kabu_cho01", "ht_lampada")
    t["facho"] = achar(hgsets[61:62], "kabu_spot", "ht_facho")
    t["facho"].pal = recolorir(t["facho"].pal, lambda r, g, b: (31, 31, 31))    # a original e sombra: aqui e luz
    for pos, esp in FIGURAS.items():
        t["cor_" + pos] = figura(hg, esp, False)
        t["sombra_" + pos] = figura(hg, esp, True)
    return t


def conjunto(orig, usadas, novas, paletas):
    """NSBTX do conjunto 32: as texturas do teatro em uso + as novas, todas alinhadas."""
    _, base = nsbtx.parse_file(bytes(narc(orig, "a/0/4/4")[61]))
    lista = [achar(narc(orig, "a/0/4/4")[61:62], n, paleta=paletas[n]) for n in sorted(usadas)] + novas
    texraw, palraw, tex, pal, vistos = bytearray(), bytearray(), [], [], set()
    for t in lista:
        if t.nome in vistos:
            continue
        vistos.add(t.nome)
        while len(texraw) % 8:
            texraw.append(0)
        tex.append((t.nome, (t.params | (len(texraw) >> 3), dict(base.tex)["kabu_fl01"][1])))
        texraw += t.dados
        while len(palraw) % 8:
            palraw.append(0)
        pal.append((t.nome + "_pl", (len(palraw) >> 3, t.z)))
        palraw += t.pal
    while len(texraw) % 8:
        texraw.append(0)
    while len(palraw) % 8:
        palraw.append(0)
    base.tex, base.pal, base.texraw, base.palraw = tex, pal, bytes(texraw), bytes(palraw)
    base.tex_order, base.pal_order = [], []
    return nsbtx.build_btx0(base), len(texraw), len(palraw)


# --- geometria --------------------------------------------------------------------------------------------------
def triangulos(md):
    """{nome do material: [[(x, y, z, u, v, (r,g,b))] * 3]} em tiles do bloco (0..32), u/v em texels."""
    m = nsbmd.Model(md)
    p = nsbmd.model_parts(md)
    mats, texb, _ = p["materials"]
    tn = {i: n for n, ids, _ in texb for i in ids}
    out = []
    for mi, si in m.draws:
        diff = struct.unpack_from("<I", mats[mi][1], 4)[0] & 0x7FFF
        for pg in nsbmd.polygons(nsbmd.decode_dl(m.dls[si])):
            v = []
            for x, y, z, u, w, ex in pg["v"]:
                c = ex[1] & 0x7FFF if ex and ex[0] == 0x20 else diff
                k = m.pos_scale / 4096 / 16
                v.append((x * k + 16, y * k, z * k + 16, u / 16, w / 16, (c & 31, c >> 5 & 31, c >> 10 & 31)))
            pr = pg["prim"]
            if pr == 0:
                ts = [v[i:i + 3] for i in range(0, len(v) - 2, 3)]
            elif pr == 1:
                ts = [t for i in range(0, len(v) - 3, 4) for t in ([v[i], v[i + 1], v[i + 2]], [v[i], v[i + 2], v[i + 3]])]
            elif pr == 2:
                ts = [[v[i], v[i + 1], v[i + 2]] if i % 2 == 0 else [v[i + 1], v[i], v[i + 2]] for i in range(len(v) - 2)]
            else:
                ts = [t for i in range(0, len(v) - 3, 2) for t in ([v[i], v[i + 1], v[i + 3]], [v[i], v[i + 3], v[i + 2]])]
            out += [(mats[mi][0], tn[mi], mats[mi][1], t) for t in ts]
    return out, m.pos_scale


class Cena:
    """materiais (nome -> (dados, textura)) e triangulos de um estado"""
    def __init__(self, molde):
        self.molde = molde
        self.mats, self.tris = {}, {}

    def material(self, nome, tex, alfa=31, pid=0):
        if nome not in self.mats:
            d = bytearray(self.molde)
            pa = struct.unpack_from("<I", d, 12)[0]
            pa = (pa & ~(0x3F << 24 | 31 << 16 | 0xC0 | 0xF)) | pid << 24 | alfa << 16 | 0xC0
            struct.pack_into("<I", d, 12, pa)
            tp = struct.unpack_from("<I", d, 20)[0]
            struct.pack_into("<I", d, 20, (tp & ~(0xF << 16)) | 3 << 16)      # repete nos dois eixos, sem espelho
            struct.pack_into("<2H", d, 32, tex.w, tex.h)
            self.mats[nome] = (bytes(d), tex.nome)
        return nome

    def quad(self, mat, tex, pts, cor=(31, 31, 31), u=None, v=None):
        """pts: cima-esq, cima-dir, baixo-dir, baixo-esq"""
        u0, u1 = u or (0, tex.w)
        v0, v1 = v or (0, tex.h)
        a, b, c, d = [(*p, q[0], q[1], cor) for p, q in zip(pts, ((u0, v0), (u1, v0), (u1, v1), (u0, v1)))]
        self.tris.setdefault(mat, []).extend([[d, c, b], [d, b, a]])

    def parede(self, mat, tex, x0, x1, z, y0, y1, cor, rep):
        self.quad(mat, tex, [(x0, y1, z), (x1, y1, z), (x1, y0, z), (x0, y0, z)], cor, u=(0, tex.w * rep))

    def de_frente(self, mat, tex, x, y, z, larg, alt):
        """plano voltado para a camera, com a base em (x, y, z)"""
        ty, tz = y + alt * UP[1], z + alt * UP[2]
        self.quad(mat, tex, [(x - larg / 2, ty, tz), (x + larg / 2, ty, tz), (x + larg / 2, y, z), (x - larg / 2, y, z)])

    def chao(self, mat, tex, x, y, z, larg, prof, cor):
        self.quad(mat, tex, [(x - larg / 2, y, z - prof / 2), (x + larg / 2, y, z - prof / 2),
                             (x + larg / 2, y, z + prof / 2), (x - larg / 2, y, z + prof / 2)], cor)


def lista(tris, pos_scale):
    cmds, last = [(0x40, [0])], None
    p16 = lambda a, b: (a & 0xFFFF) | ((b & 0xFFFF) << 16)
    k = 16 * 4096 / pos_scale
    for t in tris:
        for x, y, z, u, v, c in t:
            cmds.append((0x22, [p16(int(round(u * 16)), int(round(v * 16)))]))
            c15 = int(round(c[0])) | int(round(c[1])) << 5 | int(round(c[2])) << 10
            if c15 != last:
                cmds.append((0x20, [c15])); last = c15
            vx, vy, vz = (int(round(q * k)) for q in (x - 16, y, z - 16))
            assert all(-32768 <= q < 32768 for q in (vx, vy, vz)), (x, y, z)
            cmds.append((0x23, [p16(vx, vy), vz & 0xFFFF]))
    cmds.append((0x41, []))
    return nsbmd.encode_dl(cmds)


def modelo(base_md, cena, pos_scale):
    p = nsbmd.model_parts(base_md)
    mats, tex, pal, shapes, draws = [], {}, {}, [], []
    opacos = [n for n in cena.tris if (struct.unpack_from("<I", cena.mats[n][0], 12)[0] >> 16) & 31 == 31]
    for nome in opacos + [n for n in cena.tris if n not in opacos]:
        dados, tn = cena.mats[nome]
        k = len(mats)
        mats.append((nome, dados))
        tex.setdefault(tn, []).append(k)
        pal.setdefault(tn + "_pl", []).append(k)
        shapes.append((f"polygon{k}", 6, lista(cena.tris[nome], pos_scale)))
        draws.append((k, k))
    p["materials"] = (mats, [(n, v, 0) for n, v in tex.items()], [(n, v, 0) for n, v in pal.items()])
    p["mat_orders"] = (None, None, None)
    p["shapes"], p["shape_order"] = shapes, None
    p["sbc"] = (p["sbc"][0], draws, p["sbc"][2])
    return nsbmd.build_model(p, comportas.contagens(shapes))


def placa(orig):
    """a placa de madeira do HeartGold (modelo externo 0x1D), que vira o cartaz"""
    b = bytes(narc(orig, "a/0/4/0")[0x1D])
    md = b[:14] + struct.pack("<H", 1) + b[16:]
    ts, _ = triangulos_solto(md)
    _, t = nsbtx.parse_file(b)
    texs = {}
    for n, _ in t.tex:
        params, _, dados = t.tex_bytes(n)
        pn = next(p for p, _ in t.pal if p.startswith(n))
        texs[n] = Tex("ht_" + n[:12], params, dados, t.pal_bytes(pn), dict(t.pal)[pn][1])
    return ts, texs


def triangulos_solto(md):
    ts, k = triangulos(md)
    return [(n, t, d, [(x - 16, y, z - 16, u, v, c) for x, y, z, u, v, c in tri]) for n, t, d, tri in ts], k


def estado(k, base, nova, placa_, pos_scale):
    """k = figuras acesas (0..3); com 3 a cortina abre"""
    molde = next(d for n, t, d, _ in base if t == "kabu_fl01")
    c = Cena(molde)
    acesas = ORDEM[:k]

    def escurecer(tri, f):
        return [(x, y, z, u, v, (r * f[0], g * f[1], b * f[2])) for x, y, z, u, v, (r, g, b) in tri]

    def original(nome, tn, dados, tri, f):
        d = bytearray(dados)
        struct.pack_into("<I", d, 12, struct.unpack_from("<I", d, 12)[0] & ~0xF)   # sem luz: so a cor do vertice
        c.mats[nome] = (bytes(d), tn)
        c.tris.setdefault(nome, []).append(escurecer(tri, f))

    mesinha = []
    for nome, tn, dados, tri in base:
        xs, zs = [p[0] for p in tri], [p[2] for p in tri]
        if tn in ("kabu_spot", "kabu_spot2", "kabu_step"):    # sem escadinhas: o jogador nao sobe no palco
            continue
        if tn in ("kabu_fl04", "kabu_fl01", "h_kage") and min(xs) >= 5.4 and max(xs) <= 9.1 and min(zs) >= 9 and max(zs) <= 11.6:
            mesinha.append((nome, tn, dados, tri))
            continue
        if tn == "h_kage":
            continue
        original(nome, tn, dados, tri, ESCURO["palco" if max(zs) <= 8.6 else "plateia"])
    for dx in MESAS:
        for nome, tn, dados, tri in mesinha:
            original(nome, tn, dados, [(x + dx, *r) for x, *r in tri], ESCURO["plateia"])
    # cortina
    cor = (20, 17, 22)
    cortina, dobra = nova["cortina"], nova["dobra"]
    mc, md_ = c.material("ht_cortina", cortina), c.material("ht_dobra", dobra)
    if k < 3:
        c.parede(mc, cortina, 1, 13, Z_CORTINA, Y_PALCO, TOPO_CORTINA, cor, 6)
    else:
        c.parede(mc, cortina, 1, 4.5, Z_CORTINA, Y_PALCO, TOPO_CORTINA, cor, 2)
        c.parede(mc, cortina, 10.5, 13, Z_CORTINA, Y_PALCO, TOPO_CORTINA, cor, 1.25)
        for x0 in (4.5, 9.5):
            c.parede(md_, dobra, x0, x0 + 1, Z_CORTINA + .03, Y_PALCO, TOPO_CORTINA - .3, cor, 1)
    # holofotes, figuras, luz
    for i, (pos, x) in enumerate(XS.items()):
        aceso = pos in acesas
        lamp = nova["lampada"]
        m = c.material("ht_lamp_%s" % ("on" if aceso else "off"), lamp)
        c.de_frente(m, lamp, x, 4.55, Z_CORTINA + .35, 1.0, 1.0)
        if not aceso:
            c.tris[m][-2:] = [[(*p[:5], (13, 13, 18)) for p in t] for t in c.tris[m][-2:]]
        fig = nova[("cor_" if aceso else "sombra_") + pos]
        c.de_frente(c.material("ht_fig_" + pos, fig), fig, x, Y_PALCO + .04, Z_FIG, 2.0, 2.0)
        if aceso:
            poca, facho = nova.get("poca"), nova["facho"]
            if poca:
                mp = c.material("ht_poca_" + pos, poca, alfa=22, pid=8 + i)
                c.chao(mp, poca, x, Y_PALCO + .02, Z_FIG - .35, 3.0, 2.2, (31, 27, 15))
            mf = c.material("ht_facho_" + pos, facho, alfa=14, pid=12 + i)
            # kabu_spot e um quarto de circulo (opaco em u = 0): duas metades espelhadas fazem o cone. Cada ponto e dado
            # pela altura na tela e pela profundidade: atras da figura (6,55) e na frente do chao e da cortina
            def ponto(tela, fundo, dx):
                return (x + dx, tela * math.cos(ANG) + fundo * math.sin(ANG), -tela * math.sin(ANG) + fundo * math.cos(ANG))
            perfil = ((-1.8, 7.3, .35), (-2.5, 6.48, .63), (-4.55, 6.5, 1.45))        # (tela, profundidade, meia largura)
            for (t0, f0, m0), (t1, f1, m1) in zip(perfil, perfil[1:]):
                c.quad(mf, facho, [ponto(t0, f0, -m0), ponto(t0, f0, 0), ponto(t1, f1, 0), ponto(t1, f1, -m1)],
                       (31, 29, 21), u=(16, 0), v=(15, 17))
                c.quad(mf, facho, [ponto(t0, f0, 0), ponto(t0, f0, m0), ponto(t1, f1, m1), ponto(t1, f1, 0)],
                       (31, 29, 21), u=(0, 16), v=(15, 17))
        # lampada da mesa
        m = c.material("ht_mesa_" + pos, lamp)
        c.de_frente(m, lamp, x - .5, 2.02, 10.35, .9, .9)
    # cartaz (lido do lado oeste e do sul)
    ts, texs = placa_
    for nome, tn, dados, tri in ts:
        t = texs[tn]
        d = bytearray(dados)
        struct.pack_into("<I", d, 12, struct.unpack_from("<I", d, 12)[0] & ~0xF)
        c.mats.setdefault("ht_c_" + nome[:10], (bytes(d), t.nome))
        c.tris.setdefault("ht_c_" + nome[:10], []).append(
            [(x + 9.5, y + .95, z + 15.5, u, v, (r * .85, g * .82, b * .8)) for x, y, z, u, v, (r, g, b) in tri])
    return c


def main(alvo, orig_p, hg, cfg_p, platinum_p):
    cfg = json.load(open(cfg_p))
    orig = ndspy.rom.NintendoDSRom.fromFile(orig_p)
    plat = None
    if platinum_p:
        plat = ndspy.rom.NintendoDSRom.fromFile(platinum_p)
    else:
        print("teatro: AVISO sem a ROM do Platinum: cortina e lampadas com pecas do HeartGold, sem a poca de luz")
    rom = ndspy.rom.NintendoDSRom.fromFile(alvo)

    teatro = Land(bytes(narc(orig, "a/0/6/5")[228]))
    md = teatro.rest[:teatro.sizes[2]]
    bdhc = teatro.rest[teatro.sizes[2]:]
    base, pos_scale = triangulos(md)
    nova = pecas(orig, hg, plat)
    pl = placa(orig)
    cenas = [estado(k, base, nova, pl, pos_scale) for k in range(4)]

    proprias = {t.nome: t for t in list(nova.values()) + list(pl[1].values())}
    usadas = {tn for c in cenas for n, (_, tn) in c.mats.items() if n in c.tris and tn not in proprias}
    mats, texb, palb = nsbmd.model_parts(md)["materials"]
    palde = {i: n for n, ids, _ in palb for i in ids}
    paletas = {n: palde[ids[0]] for n, ids, _ in texb}
    btx, nt, npal = conjunto(orig, usadas, list(proprias.values()), paletas)

    perms = list(teatro.perms)
    for x, z in cfg["bloqueios"]:
        assert not perms[z * 32 + x] & 0x8000, (x, z)
        perms[z * 32 + x] |= 0x8000
    for x0, z0, x1, z1 in cfg["areas_bloqueadas"]:                   # palco e passarela: beirada que se ve
        for z in range(z0, z1 + 1):
            for x in range(x0, x1 + 1):
                perms[z * 32 + x] |= 0x8000
    capacho = [o for o in teatro.objs if struct.unpack_from("<I", o)[0] == 1]
    blocos = []
    for c in cenas:
        ld = Land(bytes(narc(orig, "a/0/6/5")[228]))
        nmd = modelo(md, c, pos_scale)
        ld.objs, ld.perms = capacho, list(perms)
        ld.sizes[2] = len(nmd)
        ld.rest = nmd + bdhc
        blocos.append(ld.pack())

    def troca(path, idx, dado):
        fid = rom.filenames.idOf(path)
        a = ndspy.narc.NARC(rom.files[fid])
        a.files[idx] = dado
        rom.files[fid] = a.save()

    # o que vai ser trocado so pode ter um dono
    from matrix import Matrix
    for i, f in enumerate(narc(rom, "a/0/4/1")):
        assert i == cfg["matriz"] or cfg["bloco"] not in Matrix(f).land, f"bloco {cfg['bloco']} tambem na matriz {i}"
    areas = [struct.unpack("<4H", f) for f in narc(rom, "a/0/4/2")]
    bm_l, tex_s = areas[cfg["area"]][:2]
    assert [a[0] for a in areas].count(bm_l) == 1 and [a[1] for a in areas].count(tex_s) == 1, "area com outro dono"

    fid = rom.filenames.idOf("a/0/6/5")
    a = ndspy.narc.NARC(rom.files[fid])
    primeiro = len(a.files)
    a.files[cfg["bloco"]] = blocos[0]
    a.files.extend(blocos[1:])
    rom.files[fid] = a.save()
    troca("a/0/4/4", tex_s, btx)
    bases = [bytes(f) for f in narc(rom, "a/1/4/8")]
    troca("a/0/4/3", bm_l, struct.pack("<2H", 1, 1))              # modelos de interior: so o capacho (1)
    i7 = rom.filenames.idOf("a/0/7/0")
    a7 = ndspy.narc.NARC(rom.files[i7])
    a7.files[bm_l], _ = nsbtx.merge(bytes(a7.files[bm_l]), [bases[1]], [bases[1]])
    rom.files[i7] = a7.save()

    fl = comportas.flags_inc(hg)
    ent = [(cfg["matriz"], 0, fl[e["flag"]], fl[e["flag_ou"]] if e.get("flag_ou") else 0, primeiro + j)
           for j, e in enumerate(cfg["estados"])]
    onde = comportas.tabela(rom, ent)
    rom.saveToFile(alvo)
    print(f"teatro: bloco {cfg['bloco']} + {primeiro}-{primeiro + 2}; textura {nt} B, paletas {npal} B, "
          f"blocos {[len(b) for b in blocos]} B; {onde}: {ent}")


if __name__ == "__main__":
    av = sys.argv[1:]
    p = None
    if "--platinum" in av:
        k = av.index("--platinum"); p = av[k + 1]; del av[k:k + 2]
    cands = [p, os.environ.get("HT_PLATINUM_ROM"),
             os.path.join(os.path.dirname(os.path.realpath(av[1])), "..", "platinum", "platinum_us.nds")]
    p = next((c for c in cands if c and os.path.isfile(c) and open(c, "rb").read(16)[12:16] == b"CPUE"), None)
    main(*av[:4], p)
