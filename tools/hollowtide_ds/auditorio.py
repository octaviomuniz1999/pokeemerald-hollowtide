#!/usr/bin/env python3
"""Auditorio de Aco (ginasio do Vessel, MAP_T25GYM0101, matriz 89): a sala em 3 estados, gerada das ROMs no build.

Sala unica de 13 x 23 casas (x 0..12, z 3..25 do bloco; ate 01/01/2027, 13 x 10): plateia na porta, com cinco fileiras livres
a frente do tapete; tres ilhas em degraus (a oeste perto da plateia, a do meio adiante, a leste junto do palco), com um console
e tres fileiras livres a frente dele; palco ao fundo; fosso entre elas. Ninguem fica atras de movel: consoles, estatuas e caixas de
som ficam na beira do fosso (pessoas e placas: 0796-auditorio-posicoes.patch). Cada faixa estica duas passarelas de 2 casas de largura:
 - 250 = VERSE (verde): plateia - ilha oeste, ilha leste - palco
 - N = CHORUS (azul): plateia - ilha do meio, ilha oeste - ilha do meio
 - N+1 = SOLO (vermelho): plateia - ilha leste, ilha do meio - ilha leste
(N = primeiro indice livre de a/0/6/5, depois do teatro). A troca e a das comportas (gancho HT_MapMatrix_Load).
So mudam o que e deste ginasio: o bloco 250, o conjunto de texturas, a lista de modelos e a area 30 (so o header 137).
Pecas: piso, fosso, paredes, faixa de risco, passarelas (cor trocada na paleta), caixas de som, aparelho e postes do
Platinum EUA (HT_PLATINUM_ROM ou ../platinum/platinum_us.nds ao lado da pasta da ROM do HeartGold); sem ela, pecas do
HeartGold (usina da a/0/4/4[44] e maquinas de interior), com aviso. Consoles, estatuas e capacho: modelos de interior
do HeartGold (a/1/4/8). Nada da Nintendo entra no repositorio.
Uso: auditorio.py ROM_ALVO ROM_ORIGINAL HG_ENGINE auditorio.json [--platinum ARQ]"""
import json, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ndspy.narc, ndspy.rom
import nsbmd, nsbtx, bdhc
from land_data import Land
import comportas
import teatro
from teatro import narc, Tex, achar, recolorir

Z0 = 1                                    # linha do desenho -> linha do bloco (a porta continua em (6, 25))
LARG = 13
PALCO, PLATEIA = (2, 7), (19, 25)          # linhas do desenho; a parede do fundo fica uma antes do palco
ILHAS = ((0, 4, 13, 17), (5, 8, 11, 15), (9, 13, 9, 13))     # x0, x1, linha inicial, linha final
CONSOLES = (1.0, 6.0, 12.0)               # centro de cada console (ocupa os 2 tiles a volta, na 1a linha da ilha)
ESTATUAS = (4, 8)                          # na 1a linha da plateia, como as caixas de som
CAIXAS = (0, 11)                           # x inicial de cada pilha da plateia (2 tiles)
CORES = {"verde": (50, 225, 90), "azul": (70, 150, 255), "vermelho": (245, 60, 95)}
# nome: (sentido, primeira linha ou coluna, largura, de, ate) em tiles do desenho; cor
PASS = {"FW": ("v", 2, 2, 17, 19, "verde"), "ES": ("v", 9, 2, 7, 9, "verde"),
        "FM": ("v", 5, 2, 15, 19, "azul"), "WM": ("h", 13, 2, 4, 5, "azul"),
        "FE": ("v", 9, 2, 13, 19, "vermelho"), "ME": ("h", 11, 2, 8, 9, "vermelho")}
ESTADOS = (("FW", "ES"), ("FM", "WM"), ("FE", "ME"))
PONTA = .3                                 # o que fica a vista de uma passarela recolhida


def andaveis(ligadas):
    """Tiles andaveis do bloco (x, z) com as passarelas dadas esticadas."""
    t = {(x, z) for x in range(LARG) for z in (*range(*PALCO), *range(*PLATEIA))}
    t |= {(x, z) for a, b, p, q in ILHAS for x in range(a, b) for z in range(p, q)}
    t -= {(int(c) + d, i[2]) for c, i in zip(CONSOLES, ILHAS) for d in (-1, 0)}
    t -= {(x, PLATEIA[0]) for x in (*ESTATUAS, *(c + d for c in CAIXAS for d in (0, 1)))}
    for n in ligadas:
        o, c, larg, a, b, _ = PASS[n]
        t |= {(c + k, z) if o == "v" else (z, c + k) for z in range(a, b) for k in range(larg)}
    return {(x, z + Z0) for x, z in t}


# --- texturas ---------------------------------------------------------------------------------------------------
def da_tex(b, nome, novo):
    return achar([b], nome, novo)


def tinta(t, cor, claro, nome):
    """copia de t com a paleta trocada: cinza/amarelo -> a cor da faixa (claro > 0 mistura com cinza)"""
    alvo = [(1 - claro) * c + claro * 190 for c in cor]

    def f(r, g, b):
        lum = (.3 * r + .59 * g + .11 * b) * 255 / 31
        return tuple(min(255, lum / 215 * a) * 31 / 255 for a in alvo)
    return Tex(nome, t.params, t.dados, recolorir(t.pal, f), t.z)


def pecas(orig, platinum):
    t = {}
    if platinum:
        sets = narc(platinum, "fielddata/areadata/area_map_tex/map_tex_set.narc")
        bm = narc(platinum, "fielddata/build_model/build_model.narc")
        for papel, nome, novo in (("piso", "gyml_base", "ht_piso"), ("fosso", "gym08mech", "ht_fosso"),
                                  ("muro", "gym08_outwall", "ht_muro"), ("risco", "gym08_door", "ht_risco")):
            t[papel] = achar(sets[29:30], nome, novo)
        t["deck"] = da_tex(bm[463], "gym08_load", "ht_deck")
        t["trilho"] = da_tex(bm[457], "gym08_te", "ht_trilho")
        for papel, nome in (("caixa", "audio_03"), ("cabecote", "audio_01"), ("tampa", "audio_02")):
            t[papel] = da_tex(bm[565], nome, "ht_" + papel)
    else:
        sets = narc(orig, "a/0/4/4")
        for papel, nome, novo in (("piso", "kn_c_yuka2", "ht_piso"), ("fosso", "kn_c_yuka1", "ht_fosso"),
                                  ("muro", "kn_c_kabe1", "ht_muro"), ("risco", "mm01_p01", "ht_risco"),
                                  ("deck", "kn_c_yuka2", "ht_deck"), ("trilho", "mm01_p01", "ht_trilho"),
                                  ("caixa", "kn_c_yuka4", "ht_caixa"), ("cabecote", "mpwr_r05", "ht_cabecote"),
                                  ("tampa", "mpwr_r09", "ht_tampa")):
            t[papel] = achar(sets[44:45], nome, novo)
    for c, rgb in CORES.items():
        t["deck_" + c] = tinta(t["deck"], rgb, .55, "ht_deck_" + c[:4])     # verd / verm
        t["trilho_" + c] = tinta(t["trilho"], rgb, 0, "ht_tril_" + c[:4])
    return t


# --- modelos oficiais assados no bloco -----------------------------------------------------------------------
def modelo_solto(b, prefixo, so_opaco=False):
    """triangulos de um modelo de construcao (BMD0 com TEX0): [(dados do material, textura, [(x, y, z, u, v, cor|None)])]
    em tiles, a partir do centro do modelo, e as texturas dele"""
    md = b[:14] + struct.pack("<H", 1) + b[16:]
    m = nsbmd.Model(md)
    mats, texb, palb = nsbmd.model_parts(md)["materials"]
    tn = {i: n for n, ids, _ in texb for i in ids}
    pn = {i: n for n, ids, _ in palb for i in ids}
    _, t = nsbtx.parse_file(b)
    texs, out = {}, []
    for mi, si in m.draws:
        attr = struct.unpack_from("<I", mats[mi][1], 12)[0]
        if so_opaco and ((attr >> 16) & 31 < 31 or (tn.get(mi) and (t.tex_bytes(tn[mi])[0] >> 26) & 7 == 6)):
            continue                                  # aneis e brilhos translucidos (fora do desenho aprovado)
        chave = (tn.get(mi), pn.get(mi))
        liso = chave[0] is None                       # material sem textura: cor do material sobre uma textura branca
        if liso:
            texs[chave] = Tex(prefixo + "liso", 3 << 26, bytes(32), struct.pack("<16H", *[0x7FFF] * 16))
        if chave not in texs:
            params, _, dados = t.tex_bytes(tn[mi])
            nome = (prefixo + str(len(texs)) + tn[mi])[:13]
            texs[chave] = Tex(nome, params, dados, t.pal_bytes(pn[mi]), dict(t.pal)[pn[mi]][1])
        for pg in nsbmd.polygons(nsbmd.decode_dl(m.dls[si])):
            v = []
            for x, y, z, u, w, ex in pg["v"]:
                c = ex[1] & 0x7FFF if ex and ex[0] == 0x20 else None
                if liso:
                    c, u, w = (struct.unpack_from("<I", mats[mi][1], 4)[0] & 0x7FFF if c is None else c), 0, 0
                k = m.pos_scale / 4096 / 16
                v.append((x * k, y * k, z * k, u / 16, w / 16,
                          None if c is None else (c & 31, c >> 5 & 31, c >> 10 & 31)))
            pr = pg["prim"]
            if pr == 0:
                ts = [v[i:i + 3] for i in range(0, len(v) - 2, 3)]
            elif pr == 1:
                ts = [q for i in range(0, len(v) - 3, 4) for q in ([v[i], v[i + 1], v[i + 2]], [v[i], v[i + 2], v[i + 3]])]
            elif pr == 2:
                ts = [[v[i], v[i + 1], v[i + 2]] if i % 2 == 0 else [v[i + 1], v[i], v[i + 2]] for i in range(len(v) - 2)]
            else:
                ts = [q for i in range(0, len(v) - 3, 2) for q in ([v[i], v[i + 1], v[i + 3]], [v[i], v[i + 3], v[i + 2]])]
            out += [(None if liso else mats[mi][1], texs[chave], tri) for tri in ts]
    return out


def modelos(orig, platinum):
    bases = [bytes(f) for f in narc(orig, "a/1/4/8")]
    m = {"console": modelo_solto(bases[160], "c"), "estatua": modelo_solto(bases[78], "e")}
    if platinum:
        bm = narc(platinum, "fielddata/build_model/build_model.narc")
        m["poste"] = modelo_solto(bytes(bm[506]), "p", so_opaco=True)
        m["som"] = modelo_solto(bytes(bm[565]), "s")
    else:
        m["poste"] = modelo_solto(bases[186], "p")
        m["som"] = modelo_solto(bases[132], "s")
    return m


# --- geometria --------------------------------------------------------------------------------------------------
class Sala(teatro.Cena):
    """coordenadas do desenho (x, y, linha); brilho 0..1 ou (r, g, b)"""
    def q(self, tex, pts, luz, u=None, v=None, u0=0, v0=0):
        a, b, _, d = pts
        dist = lambda p, q: sum((i - j) ** 2 for i, j in zip(p, q)) ** .5
        u = dist(a, b) * 16 if u is None else u
        v = dist(a, d) * 16 if v is None else v
        luz = luz if isinstance(luz, tuple) else (luz,) * 3
        self.quad(self.material(tex.nome, tex), tex, [(x, y, z + Z0) for x, y, z in pts],
                  tuple(31 * c for c in luz), u=(u0, u0 + u), v=(v0, v0 + v))

    def chao(self, tex, x0, z0, x1, z1, y=0.0, luz=1.0, **k):
        k.setdefault("u0", x0 * 16 % tex.w)
        k.setdefault("v0", z0 * 16 % tex.h)
        self.q(tex, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], luz, **k)

    def muro(self, tex, x0, x1, z, y0, y1, luz=1.0, **k):
        self.q(tex, [(x0, y1, z), (x1, y1, z), (x1, y0, z), (x0, y0, z)], luz, **k)

    def caixote(self, frente, tampa, x0, x1, z0, z1, y0, y1, luz):
        self.muro(frente, x0, x1, z1, y0, y1, luz, u=frente.w, v=frente.h)
        self.chao(tampa, x0, z0, x1, z1, y1, (.34, .34, .38), u0=0, v0=0)

    def peca(self, tris, x, y, z, luz=1.0):
        for dados, t, tri in tris:
            nome = "m" + t.nome
            if dados is None:
                self.material(nome, t)
            elif nome not in self.mats:
                d = bytearray(dados)
                pa = struct.unpack_from("<I", d, 12)[0]
                struct.pack_into("<I", d, 12, pa & ~0xF)                 # sem luz: so a cor do vertice
                self.mats[nome] = (bytes(d), t.nome)
            self.tris.setdefault(nome, []).append(
                [(vx + x, vy + y, vz + z + Z0, u, v, tuple(k * luz for k in (c or (31, 31, 31))))
                 for vx, vy, vz, u, v, c in tri])


def sala(ligadas, molde, t, m):
    c = Sala(molde)
    fundo = PALCO[0] - 1.0                                           # a parede atras do palco
    c.chao(t["fosso"], 0, PALCO[0], LARG, PLATEIA[1] - 1, -2.0, (.62, .62, .72))

    def plataforma(x0, z0, x1, z1, luz):
        c.chao(t["piso"], x0, z0, x1, z1, 0, luz)
        c.muro(t["muro"], x0, x1, z1, -2.0, 0.0, (.36, .36, .42))
        c.muro(t["risco"], x0, x1, z1 + .002, -.25, 0, .8, u=(x1 - x0) * 16, v=8)
    plataforma(0, fundo, LARG, PALCO[1], (.80, .76, .90))                       # palco
    for x0, x1, z0, z1 in ILHAS:
        plataforma(x0, z0, x1, z1, (.82, .84, .90))
    plataforma(0, PLATEIA[0], LARG, PLATEIA[1], (.70, .72, .80))                     # plateia
    for nome, (o, fixo, larg, a, b, cor) in PASS.items():
        deck, trilho = t["deck_" + cor], t["trilho_" + cor]
        for s0, s1 in [(a, b)] if nome in ligadas else [(a, a + PONTA), (b - PONTA, b)]:
            if o == "v":
                for k in range(larg):
                    c.chao(deck, fixo + k, s0, fixo + k + 1, s1, .02, 1.0, u0=0, v0=s0 * 16 % deck.h)
                for x in (fixo - .02, fixo + larg - .14):
                    c.chao(trilho, x, s0, x + .16, s1, .22, 1.0)
                    c.muro(trilho, x, x + .16, s1, -.25, .22, .7)
                c.muro(t["muro"], fixo, fixo + larg, s1, -.3, 0, .45)
            else:
                for k in range(larg):
                    c.chao(deck, s0, fixo + k, s1, fixo + k + 1, .02, 1.0)
                for z in (fixo - .02, fixo + larg - .1):
                    c.chao(trilho, s0, z, s1, z + .18, .22, 1.0)
                c.muro(t["muro"], s0, s1, fixo + larg, -.3, 0, .45)
    for x, ilha in zip(CONSOLES, ILHAS):
        c.peca(m["console"], x, 0, ilha[2] + .55)
    # fundo do palco: parede, amplificadores empilhados, aparelho e postes
    c.muro(t["muro"], 0, LARG, fundo, 0, 4.6, (.30, .29, .38))
    c.muro(t["risco"], 0, LARG, fundo + .01, 0, .3, .7, u=LARG * 16, v=8)
    pilhas = [(x, fundo + .02, fundo + .7) for x in (.3, 2.35, 8.75, 10.8)]
    pilhas += [(x + .05, PLATEIA[0] + .1, PLATEIA[0] + .8) for x in CAIXAS]
    for x0, z0, z1 in pilhas:
        for y0 in (0, 1.25):
            c.caixote(t["caixa"], t["tampa"], x0, x0 + 1.9, z0, z1, y0, y0 + 1.2, .62)
    for x0, z0, _ in pilhas[:4]:                                     # cabecote so nas do palco
        c.caixote(t["cabecote"], t["tampa"], x0 + .1, x0 + 1.8, z0, z0 + .58, 2.45, 3.1, .95)
    for x in (4.9, 8.1):
        c.peca(m["poste"], x, 0, fundo + .7)
    c.peca(m["som"], 6.5, 1.9, fundo + .15, .9)
    for x in ESTATUAS:
        c.peca(m["estatua"], x + .5, 0, PLATEIA[0] + .4, .85)
    return c


def conjunto(orig, ts, novas):
    """NSBTX da area so com as texturas usadas, alinhadas."""
    _, base = nsbtx.parse_file(bytes(narc(orig, "a/0/4/4")[ts]))
    extra = base.tex[0][1][1]
    texraw, palraw, tex, pal = bytearray(), bytearray(), [], []
    for t in novas:
        assert len(t.nome) <= 13 and t.nome not in [n for n, _ in tex], t.nome
        while len(texraw) % 8:
            texraw.append(0)
        tex.append((t.nome, (t.params | (len(texraw) >> 3), extra)))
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


def main(alvo, orig_p, hg, cfg_p, platinum_p):
    cfg = json.load(open(cfg_p))
    orig = ndspy.rom.NintendoDSRom.fromFile(orig_p)
    plat = None
    if platinum_p:
        plat = ndspy.rom.NintendoDSRom.fromFile(platinum_p)
    else:
        print("auditorio: AVISO sem a ROM do Platinum: piso, fosso, passarelas, caixas de som e postes com pecas do HeartGold")
    rom = ndspy.rom.NintendoDSRom.fromFile(alvo)

    # molde do modelo e dos materiais: o teatro de Ecruteak (o mesmo do Teatro dos Ecos, ja provado)
    molde_land = Land(bytes(narc(orig, "a/0/6/5")[228]))
    md = molde_land.rest[:molde_land.sizes[2]]
    base, pos_scale = teatro.triangulos(md)
    molde = next(d for n, t, d, _ in base if t == "kabu_fl01")
    tex, mods = pecas(orig, plat), modelos(orig, plat)
    cenas = [sala(lig, molde, tex, mods) for lig in ESTADOS]
    todas = {t.nome: t for t in list(tex.values()) + [t for tris in mods.values() for _, t, _ in tris]}
    usadas = {tn for c in cenas for n, (_, tn) in c.mats.items() if n in c.tris}
    assert all(len(n) <= 16 for c in cenas for n in c.mats)

    # o que vai ser trocado so pode ter um dono
    from matrix import Matrix
    for i, f in enumerate(narc(rom, "a/0/4/1")):
        assert i == cfg["matriz"] or cfg["bloco"] not in Matrix(f).land, f"bloco {cfg['bloco']} tambem na matriz {i}"
    areas = [struct.unpack("<4H", f) for f in narc(rom, "a/0/4/2")]
    bm_l, tex_s = areas[cfg["area"]][:2]
    assert [a[0] for a in areas].count(bm_l) == 1 and [a[1] for a in areas].count(tex_s) == 1, "area com outro dono"
    btx, nt, npal = conjunto(orig, tex_s, [todas[n] for n in sorted(usadas)])

    original = Land(bytes(narc(orig, "a/0/6/5")[cfg["bloco"]]))
    porta = (6, 25)
    capacho = [o for o in original.objs if struct.unpack_from("<I", o)[0] == 1]
    assert len(capacho) == 1
    chao = bdhc.build([(0, 0, 32, 32, 0, 0, None)]).pack()
    blocos, contagem = [], []
    for c, lig in zip(cenas, ESTADOS):
        ld = Land(bytes(narc(orig, "a/0/6/5")[cfg["bloco"]]))
        nmd = teatro.modelo(md, c, pos_scale)
        perms = [0x8000] * 1024
        for x, z in andaveis(lig):
            perms[z * 32 + x] = 0
        perms[porta[1] * 32 + porta[0]] = original.perms[porta[1] * 32 + porta[0]]
        ld.objs, ld.perms = capacho, perms
        ld.sizes[2], ld.sizes[3] = len(nmd), len(chao)
        ld.rest = nmd + chao
        blocos.append(ld.pack())
        contagem.append(sum(len(t) for t in c.tris.values()))

    def troca(path, idx, dado):
        fid = rom.filenames.idOf(path)
        a = ndspy.narc.NARC(rom.files[fid])
        a.files[idx] = dado
        rom.files[fid] = a.save()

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
    ent = [(cfg["matriz"], 0, fl[f], 0, primeiro + j) for j, f in enumerate(cfg["flags"])]
    onde = comportas.tabela(rom, ent)
    rom.saveToFile(alvo)
    print(f"auditorio: bloco {cfg['bloco']} + {primeiro}-{primeiro + 1}; textura {nt} B, paletas {npal} B, triangulos "
          f"{contagem}, blocos {[len(b) for b in blocos]} B; {onde}: {ent}")


if __name__ == "__main__":
    av = sys.argv[1:]
    p = None
    if "--platinum" in av:
        k = av.index("--platinum"); p = av[k + 1]; del av[k:k + 2]
    if p == "nenhum":
        p = None
    else:
        cands = [p, os.environ.get("HT_PLATINUM_ROM"),
                 os.path.join(os.path.dirname(os.path.realpath(av[1])), "..", "platinum", "platinum_us.nds")]
        p = next((c for c in cands if c and os.path.isfile(c) and open(c, "rb").read(16)[12:16] == b"CPUE"), None)
    main(*av[:4], p)
