#!/usr/bin/env python3
"""Ginasio do Nevard (T07GYM0101, matriz 258): blocos de mapa da estufa nas 3 comportas e a tabela do gancho HT_MapMatrix_Load.
(22/12: a estufa nova, de interior_grade.py + estufa_nevard.txt + estufa_texturas.py, substitui o desenho de Celadon; as
funcoes estado()/gate_quads() abaixo sao do desenho antigo e nao sao mais chamadas.)
Entra no build.sh (comportas.json da pasta de conteudo), na ROM pronta, depois dos blocos de land.json.
Uso: comportas.py ROM_ALVO ROM_ORIGINAL HG_ENGINE comportas.json
 - a/0/4/4 [52] (texturas do ginasio): +agua (pond_on do conjunto 9: 512 B) e paletas novas (canal seco, canteiro seco)
 - 374 (celula 1, y 32-47): comporta 1 FECHADA = canal seco + canteiros secos; N = comporta 1 aberta (agua + passarela)
 - 316 (celula 0, y 0-31): comportas 2 e 3 FECHADAS; N+1 = so a 2 aberta; N+2 = a 2 e a 3 abertas
   (N = primeiro indice livre de a/0/6/5 na hora, nunca fixo)
 - a tabela do gancho (src/ht_matrix.c, marcador "HTALTBK1") recebe matriz, celula, flags (de hollowtide_flags.inc) e blocos
Cada comporta e uma faixa de 2 linhas de canal de ponta a ponta do ginasio (x 1..13) com bordas de pedra e canteiros
no topo das bordas (secos/verdes); a colisao bloqueia os tiles livres da faixa, menos a coluna da passarela quando a
comporta esta aberta.
ATENCAO (QA): o savestate do DeSmuME guarda a tabela de tamanhos do NARC: gere o estado (ds_intro.py) na ROM final;
mudar o tamanho de um bloco depois dele trava o jogo ('Undefined instruction')."""
import os, sys, struct, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ndspy.narc, ndspy.rom
import nsbmd, nsbtx
from land_data import Land

# comportas: bloco de origem, deslocamento y do bloco no mundo, linhas da faixa (locais), coluna da passarela
GATES = {1: dict(base=374, y0=32, rows=(41, 42), bx=7), 2: dict(base=316, y0=0, rows=(28, 29), bx=3),
         3: dict(base=316, y0=0, rows=(21, 22), bx=7)}
X0, X1 = 1, 14                      # faixa de x (tiles) de parede a parede
F = 900 / 1024                      # altura do piso (yuka1)
WATER, DECK, COPE = F + 0.02, F + 0.07, F + 0.45
T = 1024


def rgb(c): return ((c & 31) * 255 // 31, (c >> 5 & 31) * 255 // 31, (c >> 10 & 31) * 255 // 31)
def pack(r, g, b): return (min(31, int(r) * 31 // 255)) | (min(31, int(g) * 31 // 255) << 5) | (min(31, int(b) * 31 // 255) << 10)


def tex_size_ok(params, n): return nsbtx.tex_size(params) == n


def tileset(rom_alvo):
    """Acrescenta ao conjunto 52 a agua e as paletas secas. Devolve (novo NSBTX, bytes de textura)."""
    A = ndspy.narc.NARC(rom_alvo.getFileByName("a/0/4/4"))
    _, area = nsbtx.parse_file(bytes(A.files[52]))
    _, don = nsbtx.parse_file(bytes(A.files[9]))
    tex, pal = dict(area.tex), dict(area.pal)
    texraw, palraw = bytearray(area.texraw), bytearray(area.palraw)
    if "pond_on" not in tex:                  # acrescentar textura travava o jogo: troca no lugar a cliff01gs (512 B, sem uso no ginasio)
        params, extra, data = don.tex_bytes("pond_on")
        i = [n for n, _ in area.tex].index("cliff01gs")
        off = (area.tex[i][1][0] & 0xFFFF) << 3
        assert tex_size_ok(area.tex[i][1][0], len(data))
        texraw[off:off + len(data)] = data
        area.tex[i] = ("pond_on", ((params & ~0xFFFF) | (off >> 3), extra))
    # Texturas da estufa: todas oficiais (pixels e cores originais, copiados de outros conjuntos do HGSS), gravadas no lugar de
    # texturas sem uso na estufa, com o mesmo tamanho e formato. Origem de cada peca: tabela abaixo.
    #   (textura do conjunto 52, conjunto de origem, textura de origem, paleta de origem, nome da paleta nova)
    DOADORAS = (("t_j_kabe1", 2, "roadkk_01", "roadkk_01_pl", "ht_piso"),         # piso: calcamento das rotas
                ("t_j_kabe2", 2, "fieldkk01", "fieldkk01_pl", "ht_terra"),        # terra seca: canal vazio e canteiro seco
                ("t_j_slope", 28, "ki_gym_g1", "ki_gym_g1", "ht_tijolo"),         # muretas e paredes baixas
                ("t_j_karten", 44, "win03", "win03_pl", "ht_vidro"),              # vidro
                ("t_j_hana2", 25, "10yuka_01", "10yuka_01_pl", "ht_madeira"),     # madeira: nave, passarela, palco, moldura
                ("t_j_fuch", 25, "d_mat01", "d_mat01", "ht_tapete"))              # tapete de saida
    nomes_tex = [n for n, _ in area.tex]
    pal_doadas = []; flag_pal = {}
    for slot, cj, nome, pnome, novo_pal in DOADORAS:
        _, dd = nsbtx.parse_file(bytes(A.files[cj]))
        data = dd.tex_bytes(nome)[2]
        i = nomes_tex.index(slot)
        off = (area.tex[i][1][0] & 0xFFFF) << 3
        assert len(data) == nsbtx.tex_size(area.tex[i][1][0]), (slot, nome)
        assert (dd.tex_bytes(nome)[0] >> 20) & 0x3F == (area.tex[i][1][0] >> 20) & 0x3F and (dd.tex_bytes(nome)[0] >> 26) & 7 == (area.tex[i][1][0] >> 26) & 7, (slot, nome)
        texraw[off:off + len(data)] = data
        area.tex[i] = (slot, (area.tex[i][1][0] & ~(1 << 29), area.tex[i][1][1]))
        pal_doadas.append((novo_pal, dd.pal_bytes(pnome), dict(dd.pal)[pnome][1]))
        flag_pal[novo_pal] = dict(dd.pal)[pnome][1]
    # Flores animadas oficiais (23/12): flower01 e flower02 do HGSS (conjunto 2), no lugar de t_j_mark e t_j_kadan1 (128 B, mesmo
    # formato, sem uso na estufa); o nome muda para o da flor, e o HGSS (a/1/3/9) troca os 3 quadros dela sozinho.
    #   (textura do conjunto 52, textura oficial, paleta oficial, paleta do conjunto 52)
    FLORES = (("t_j_mark", "flower01", "flower01", "t_j_mark_pl"), ("t_j_kadan1", "flower02", "flower02", "t_j_kadan1_pl"))
    _, d2 = nsbtx.parse_file(bytes(A.files[2]))
    for slot, nome, pnome, pslot in FLORES:
        nomes = [n for n, _ in area.tex]
        i = nomes.index(slot) if slot in nomes else nomes.index(nome)
        params, extra, data = d2.tex_bytes(nome)
        off = (area.tex[i][1][0] & 0xFFFF) << 3
        assert len(data) == nsbtx.tex_size(area.tex[i][1][0]) == 128
        texraw[off:off + len(data)] = data
        area.tex[i] = (nome, ((area.tex[i][1][0] & 0xFFFF) | (params & ~0xFFFF), extra))
        pn = [n for n, _ in area.pal]; j = pn.index(pslot) if pslot in pn else pn.index(pnome)
        po = area.pal[j][1][0] << 3; pdata = d2.pal_bytes(pnome)
        assert len(pdata) == len(area.pal_bytes(pn[j])) == 16
        palraw[po:po + 16] = pdata
        area.pal[j] = (pnome, (area.pal[j][1][0], 0))
    pond_pal = don.pal_bytes("pond_on")
    for name, data in (("pond_on", pond_pal),) + tuple((n, d) for n, d, _ in pal_doadas):
        if name not in pal:
            while len(palraw) % 8: palraw.append(0)
            area.pal.append((name, (len(palraw) >> 3, flag_pal.get(name, 0)))); palraw += data
        else:                                    # ja existe (ROM de prova refeita): regrava no lugar, mesmo tamanho
            o = dict(area.pal)[name][0] << 3
            if len(area.pal_bytes(name)) == len(data): palraw[o:o + len(data)] = data
    area.texraw, area.palraw = bytes(texraw), bytes(palraw)
    area.tex_order, area.pal_order = [], []
    return nsbtx.build_btx0(area), len(texraw)


# --- geometria ------------------------------------------------------------------------------------------------
class Quads:
    def __init__(self): self.q = []

    def add(self, verts, color):             # verts [(x, y, z, u, v)] em tiles, sentido anti-horario visto de fora
        self.q.append((verts, color))

    def flat(self, x0, z0, x1, z1, y, color=0x7FFF, k=256):
        u = lambda x: k * (x - 16); v = lambda z: k * (z - 16)
        self.add([(x0, y, z1, u(x0), v(z1)), (x1, y, z1, u(x1), v(z1)), (x1, y, z0, u(x1), v(z0)), (x0, y, z0, u(x0), v(z0))], color)

    def wall_s(self, x0, x1, z, y0, y1, color=0x5EF7):     # parede voltada para o sul (+z)
        u = lambda x: 256 * (x - 16)
        self.add([(x0, y0, z, u(x0), 256 * (1 - y1)), (x1, y0, z, u(x1), 256 * (1 - y1)),
                  (x1, y1, z, u(x1), 256 * (1 - y0)), (x0, y1, z, u(x0), 256 * (1 - y0))], color)

    def dl(self):
        cmds, last = [(0x40, [1])], None
        p16 = lambda a, b: (a & 0xFFFF) | ((b & 0xFFFF) << 16)
        for verts, color in self.q:
            for x, y, z, u, v in verts:
                cmds.append((0x22, [p16(int(round(u)), int(round(v)))]))
                if color != last:
                    cmds.append((0x20, [color])); last = color
                cmds.append((0x23, [p16(int(round((x - 16) * T)), int(round(y * T))), int(round((z - 16) * T)) & 0xFFFF]))
        cmds.append((0x41, []))
        return nsbmd.encode_dl(cmds)


def gate_quads(g, aberta):
    """Quads por material para a comporta g (linhas locais). aberta = passarela estendida e agua."""
    c = GATES[g]; r0, r1 = (r - c["y0"] for r in c["rows"]); z0, z1 = r0, r1 + 1; bx = c["bx"]
    out = {"leito": Quads(), "pedra": Quads(), "tabua": Quads(), "planta": Quads()}
    for x in range(X0, X1, 4):               # quads de no maximo 4 tiles
        out["leito"].flat(x, z0, min(x + 4, X1), z1, WATER)
    cope_x = [(x, x + 1) for x in range(X0, X1) if not (aberta and x == bx)]
    for xa, xb in cope_x:
        out["planta"].flat(xa, z1 - 0.5, xb, z1, COPE, 0x7FFF, 512)    # borda sul (dentro da faixa): canteiro no topo e pedra na frente
        out["pedra"].wall_s(xa, xb, z1, F, COPE)
        out["planta"].flat(xa, z0, xb, z0 + 0.5, COPE, 0x7FFF, 512)    # borda norte
        out["pedra"].wall_s(xa, xb, z0 + 0.5, F, COPE)
    if aberta:                                # passarela: deck ao nivel do piso, de borda a borda
        out["tabua"].flat(bx, z0, bx + 1, z1, DECK, 0x7FFF)
    else:                                     # passarela recolhida: tabuas de pe junto a borda norte
        out["tabua"].wall_s(bx + 0.1, bx + 0.9, z0 + 0.52, F, F + 0.85, 0x7FFF)
    return out, (z0, z1)


# --- modelo ---------------------------------------------------------------------------------------------------
def contagens(shapes):
    """Contagem do cabecalho do modelo (vertices, poligonos, triangulos, quadrilateros); o motor usa para reservar memoria
    (sem atualizar, o DS cai com 'Undefined instruction' ao carregar o bloco)."""
    V = T = Q = 0
    for _, _, dl in shapes:
        for q in nsbmd.polygons(nsbmd.decode_dl(dl)):
            k = len(q["v"]); V += k
            if q["prim"] == 0: T += k // 3
            elif q["prim"] == 1: Q += k // 4
            elif q["prim"] == 2: T += k - 2
            else: Q += (k - 2) // 2
    return V, T + Q, T, Q


def estado(land_bytes, y0, abertas, gates_aqui):
    """Bloco em um estado: abertas = conjunto de comportas abertas (1..3); gates_aqui = comportas deste bloco."""
    ld = Land(land_bytes)
    md = ld.rest[:ld.sizes[2]]; bd = ld.rest[ld.sizes[2]:]
    p = nsbmd.model_parts(md)
    mats, texb, palb = p["materials"]
    mats = list(mats); texb = [list(t) for t in texb]; palb = [list(t) for t in palb]
    names = [n for n, _ in mats]
    shapes = list(p["shapes"]); draws = list(p["sbc"][1])
    # materiais novos
    def novo(nome, base, tex, pal):
        mats.append((nome, dict(mats)[base])); k = len(mats) - 1
        for lst, n in ((texb, tex), (palb, pal)):
            e = next((e for e in lst if e[0] == n), None)
            if e: e[1].append(k)
            else: lst.append([n, [k], 0])
        return k
    # materiais novos partem do yuka1 (sem luz, so cor de vertice): o 'ueki' original e os outros nao aparecem assim
    ms = novo("ht_planta_seco", "yuka1", "t_j_ueki", "ht_ueki_seco")
    mg = novo("ht_planta", "yuka1", "t_j_ueki", "t_j_ueki_pl")
    mp = novo("ht_pedra", "yuka1", "t_j_kabe2", "t_j_kabe2_pl")
    mt = novo("ht_tabua", "yuka1", "t_j_yuka1", "ht_tabua")
    mw = novo("ht_agua", "yuka1", "pond_on", "pond_on")
    md_ = novo("ht_leito", "yuka1", "pond_on", "ht_canal_seco")
    def add(mat, flag, dl):
        shapes.append((f"polygon{len(shapes)}", flag, dl)); draws.append((mat, len(shapes) - 1))
    for g in gates_aqui:
        q, _ = gate_quads(g, g in abertas)
        add(mw if g in abertas else md_, 6, q["leito"].dl())
        add(mp, 6, q["pedra"].dl())
        add(mt, 6, q["tabua"].dl())
        add(mg if g in abertas else ms, 6, q["planta"].dl())
    p["materials"] = (mats, [tuple(t) for t in texb], [tuple(t) for t in palb])
    p["mat_orders"] = (None, None, None)
    p["shapes"] = shapes; p["shape_order"] = None
    p["sbc"] = (p["sbc"][0], draws, p["sbc"][2])
    nmd = nsbmd.build_model(p, contagens(shapes))
    ld.sizes[2] = len(nmd); ld.rest = nmd + bd
    # colisao: tiles livres da faixa ficam bloqueados; a passarela abre so com a comporta aberta
    for g in gates_aqui:
        c = GATES[g]
        for r in c["rows"]:
            for x in range(X0, X1):
                i = (r - c["y0"]) * 32 + x
                livre_orig = not (Land(land_bytes).perms[i] & 0x8000)
                if x == c["bx"] and g in abertas: continue
                if livre_orig or x == c["bx"]: ld.perms[i] |= 0x8000
    return ld.pack()



def gerar_blocos(rom, orig):
    """Grava os 5 estados e o conjunto de texturas em rom (ndspy). Devolve N, o primeiro bloco novo."""
    base = ndspy.rom.NintendoDSRom.fromFile(orig)
    O = ndspy.narc.NARC(base.getFileByName("a/0/6/5")).files
    fid = rom.filenames.idOf("a/0/6/5")
    narc = ndspy.narc.NARC(rom.files[fid])
    primeiro = len(narc.files)
    import interior_grade as ig
    base316 = bytes(O[316])                    # cabecalho e materiais do conjunto 52; o desenho todo vem de estufa_nevard.txt
    estados = {374: ig.bloco(base316, 32, set()), 316: ig.bloco(base316, 0, set()),
               primeiro: ig.bloco(base316, 32, {1}),
               primeiro + 1: ig.bloco(base316, 0, {2}),
               primeiro + 2: ig.bloco(base316, 0, {2, 3})}
    for k, v in sorted(estados.items()):
        if k < len(narc.files): narc.files[k] = v
        else:
            assert k == len(narc.files); narc.files.append(v)
    rom.files[fid] = narc.save()
    tid = rom.filenames.idOf("a/0/4/4")
    A = ndspy.narc.NARC(rom.files[tid]); novo_set, nt = tileset(rom)
    A.files[52] = novo_set; rom.files[tid] = A.save()
    return primeiro, nt


MAGIC = b"HTALTBK1"


def tabela(rom, entradas):
    """Escreve as entradas [(matriz, celula, flag, flag_ou, bloco)] na tabela do gancho, achada pelo marcador num arquivo
    (codigo do hg-engine) ou overlay sem compressao. Falha se nao achar exatamente uma."""
    alvos = [("arm9", None)] + [("arquivo", i) for i in range(len(rom.files))]
    achados = []
    for kind, i in alvos:
        b = rom.arm9 if kind == "arm9" else rom.files[i]
        k = b.find(MAGIC)
        if k >= 0:
            achados.append((kind, i, k))
            assert b.find(MAGIC, k + 1) < 0, "marcador repetido"
    assert len(achados) == 1, f"tabela do gancho HT_MapMatrix_Load: {len(achados)} achada(s) (falta src/ht_matrix.c?)"
    kind, i, k = achados[0]
    b = bytearray(rom.arm9 if kind == "arm9" else rom.files[i])
    nmax = 8
    assert len(entradas) <= nmax
    n0 = struct.unpack_from("<I", b, k + 8)[0]             # comportas.py e depois teatro.py somam na mesma tabela
    assert n0 + len(entradas) <= nmax, "tabela do gancho cheia"
    ja = {struct.unpack_from("<H", b, k + 12 + 12 * j)[0] for j in range(n0)}
    assert not ja & {e[0] for e in entradas}, "tabela ja preenchida para esta matriz"
    struct.pack_into("<I", b, k + 8, n0 + len(entradas))
    for j, e in enumerate(entradas):
        struct.pack_into("<6H", b, k + 12 + 12 * (n0 + j), *e, 0)
    if kind == "arm9": rom.arm9 = bytes(b)
    else: rom.files[i] = bytes(b)
    return f"{kind} {i if i is not None else ''} +0x{k:x}"


def flags_inc(hg):
    import re
    t = open(os.path.join(hg, "data/scr_seq/include/hollowtide_flags.inc")).read()
    return {k: int(v) for k, v in re.findall(r"\.equ\s+(FLAG_HT_\w+)\s*,\s*(\d+)", t)}


def alavancas(rom):
    """Alavancas oficiais do ginasio de Azalea (bm_room 117 gym02switch = azul, aberta; 122 gym02switch_r = vermelha, fechada)
    no lugar das rodas: a lista de construcoes da area da estufa (a/0/4/3[50]) passa a ter so esses dois modelos, e o conjunto
    de texturas dela (a/0/7/0[50]) as texturas deles (pixels e cores originais; as texturas de Celadon sem uso saem)."""
    base = [bytes(f) for f in ndspy.narc.NARC(rom.getFileByName("a/1/4/8")).files]
    i3 = rom.filenames.idOf("a/0/4/3"); a3 = ndspy.narc.NARC(rom.files[i3])
    a3.files[50] = struct.pack("<3H", 2, 117, 122); rom.files[i3] = a3.save()
    i7 = rom.filenames.idOf("a/0/7/0"); a7 = ndspy.narc.NARC(rom.files[i7])
    a7.files[50], novos = nsbtx.merge(bytes(a7.files[50]), [base[117], base[122]], [base[117], base[122]])
    rom.files[i7] = a7.save()
    return len(a7.files[50])


def area_animada(rom, anim=0):
    """Agua em movimento na estufa (23/12): o 3o campo da area 52 (a/0/4/2, 8 bytes: lista de construcoes, conjunto de texturas,
    animacao de textura, flags; 0xFFFF = nenhuma) passa a escolher a animacao 0 de a/1/4/0 (area00_ani, a das rotas), que
    desliza o material de nome 'pond_on' (o da agua em interior_grade.py). So o header 395 usa a area 52."""
    i = rom.filenames.idOf("a/0/4/2"); a = ndspy.narc.NARC(rom.files[i])
    bm, ts, _, fl = struct.unpack("<4H", a.files[52])
    assert (bm, ts) == (50, 52), (bm, ts)
    a.files[52] = struct.pack("<4H", bm, ts, anim, fl); rom.files[i] = a.save()
    return anim


def main(alvo, orig, hg, cfg):
    c = json.load(open(cfg))
    fl = flags_inc(hg)
    rom = ndspy.rom.NintendoDSRom.fromFile(alvo)
    primeiro, nt = gerar_blocos(rom, orig)
    print("alavancas: conjunto de texturas da lista 50 com %d bytes" % alavancas(rom))
    print("agua animada: area 52 com a animacao de textura %d" % area_animada(rom))
    ent = [(c["matriz"], e["celula"], fl[e["flag"]], fl[e["flag_ou"]] if e.get("flag_ou") else 0, primeiro + e["bloco"])
           for e in c["entradas"]]
    onde = tabela(rom, ent)
    rom.saveToFile(alvo)
    print("comportas: blocos novos %d-%d; tabela em %s: %s; bytes de textura do conjunto 52: %d"
          % (primeiro, primeiro + 2, onde, ent, nt))


if __name__ == "__main__":
    main(*sys.argv[1:5])
