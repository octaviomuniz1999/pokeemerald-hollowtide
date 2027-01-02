#!/usr/bin/env python3
"""Tela de AREA da Pokedex (HeartGold, overlay 18) para Lunia. Roda depois do build (e do mapa_voo.py).

Nada vai para o git alem das regras: desenho e tabelas sao montados a partir da ROM.
  - fundo: NARC a/0/6/8, item 86 (desenho 512x256) com as pecas do item 87; mesmo tracado do mapa aprovado
    (mapa_voo.json), so com pecas desta tela. Casa da area = casa do mapa (x - 1, y + 3);
  - areas por especie: NARC a/1/3/3, geradas dos encontros da propria ROM (a/0/3/7, indice no map header): capim por
    periodo, surf, as tres varas, quebrar pedra e o peixe da noite. Headbutt, enxame e radio ficam de fora (o jogo
    nao da acesso). Membros: 0 marcadores de caverna {x, y, 0, 0}; 1 areas de fora {x, y, l, a, 32 bytes};
    2 + banco * passo + especie = lista de ids terminada em 0 (bancos 0..2 caverna manha/dia/noite, 3..5 fora
    manha/dia/noite, 6 e 7 "sem horario", aqui vazios). x = casa do mapa, y = casa - 2;
  - overlay 18: tabela id -> map header (fora e cavernas) e a ordem da lista de nomes; o rosto do jogador usa
    x = 2 * celula + 4 (como no mapa); sem troca Johto/Kanto (so ha uma regiao): um rotulo so, mesmo com a Dex nacional;
  - overlay 18: sem as formas de destaque fixas por header do HeartGold (a forma e sempre a da tabela);
  - banco de texto 802: "JOHTO"/"KANTO" viram o rotulo; nos bancos da avaliacao, "Johto Pokedex" vira "Lunia Pokedex".
    A capa ("JOHTO POKeDEX", a/0/6/8 membro 7) continua: o HeartGold nao tem a letra U nessa fonte (so o NATIONAL).
Os nomes da lista sao os mapsec dos headers: mapas com o mesmo nome viram uma area so; uma caverna so aparece a parte
quando a especie nao esta do lado de fora com o mesmo nome.
Uso: mapa_dex.py apply ROM.nds HG_ENGINE mapa_voo.json mapa_dex.json     (grava na propria ROM)
     mapa_dex.py preview ROM.nds mapa_voo.json SAIDA.png                (ROM sem o apply)
"""
import json, os, re, struct, subprocess, sys, tempfile
import numpy as np
from PIL import Image
import ndspy.code, ndspy.lz10, ndspy.narc, ndspy.rom
import mapa_voo as M

OV, RAM = 18, 0x021E5900
TAB_FORA, TAB_CAVERNA, TAB_ORDEM = 0x021F9954, 0x021F98D8, 0x021F99E0
N_FORA, N_CAVERNA, N_ORDEM = 70, 26, 142
TXT_BANCO, TXT_REGIOES = 802, (65, 66)
# avaliacao da Pokedex: (banco, quantos "Johto Pokedex"); o 271 e o menu, o 503 o diploma, o 666 as falas da nota
TXT_AVALIACAO = ((271, 1), (503, 1), (666, 6))
TAM_ENC = 196
# overlay 18: (endereco, bytes originais, bytes novos)
CODIGO = (
    # rosto (sem a pagina de Kanto): bl rosto, que le a casa na mesma tabela do mapa de Voar (mapa_voo.casas_rosto)
    (0x021F4104, "172a02d3163a1004020c", "00f00cf9c046c046c046"),
    # a tela de AREA se monta como antes da Dex nacional (um rotulo so, sem SELECT); a lista da Dex nao muda
    (0x021E756E, "55d0", "c046"),
    (0x021E77BA, "14d1", "c046"),
    (0x021E7C16, "0dd1", "0de0"),                                   # desenho de baixo: o de uma regiao (item 80)
    (0x021E69E8, "0dd1", "c046"),
    (0x021EE140, "0a4bc258", "00207047"),                           # trocar de regiao: nunca
    (0x021EE17C, "38d0", "38e0"),                                   # nao animar os dois botoes
    (0x021F02CC, "32d1", "32e0"),                                   # um rotulo
    (0x021F6B46, "19d1", "19e0"),                                   # SELECT / L / R: nada
    # destaque com forma fixa por header no HeartGold (10/414, 18, 24/422 e marcas de caverna): em Lunia a forma vem
    # sempre da tabela (a/1/3/3). O header 18 e a Route 9, que acendia como a rota vertical 1x2 de Johto
    (0x021F41D8, "04d1", "04e0"),
    (0x021F41EC, "0ad1", "0ae0"),
    (0x021F420C, "04d1", "04e0"),
    (0x021F4318, "f4f7fefb7c28", "00202870f8bd"),                    # destaque sem forma especial: sai da funcao aqui
)
# no lugar do codigo morto acima (0x21F4320): r2 = cx, r3 = cz -> r2 = x da casa, r3 = y - 2
#   movs r0,#9; muls r0,r3; adds r0,r2; cmp r0,#153; bcc +0; movs r0,#0; lsls r0,#1; ldr r1,=TAB; ldrh r0,[r1,r0]
#   lsls r2,r0,#24; lsrs r2,#24; lsrs r3,r0,#8; subs r3,#2; bx lr; .word TAB
ROSTO = 0x021F4320
ORDEM_USADA = 64                     # entradas de TAB_ORDEM para os headers; o resto guarda a tabela do rosto
ROSTO_TAB = TAB_ORDEM + 4 * ORDEM_USADA
ROSTO_COD = (struct.pack("<14H", 0x2009, 0x4358, 0x1880, 0x2800 | M.CEL_N, 0xD300, 0x2000, 0x0040, 0x4903, 0x5A08,
                         0x0602, 0x0E12, 0x0A03, 0x3B02, 0x4770) + struct.pack("<I", ROSTO_TAB))
NF, SURF, PEDRA, VARA1, VARA2, VARA3 = range(6)


def especies(enc):
    """{periodo 0..2: {especie}} de um registro de encontros (formato do HeartGold, 196 bytes)."""
    taxas = enc[:6]

    def lista(o, n):
        return [struct.unpack_from("<H", enc, o + 4 * i + 2)[0] for i in range(n)]
    sempre = []
    if taxas[SURF]:
        sempre += lista(100, 5)
    if taxas[PEDRA]:
        sempre += lista(120, 2)
    for i, o in enumerate((128, 148, 168)):
        if taxas[VARA1 + i]:
            sempre += lista(o, 5)
    peixe_noite = struct.unpack_from("<H", enc, 192)[0]
    out = {}
    for t in range(3):
        s = list(sempre)
        if taxas[NF]:
            s += struct.unpack_from("<12H", enc, 20 + 24 * t)
        if t == 2 and (taxas[VARA2] or taxas[VARA3]):
            s.append(peixe_noite)
        out[t] = {v & 0x7FF for v in s} - {0}
    return out


def formas(hg):
    """{numero de forma (regional etc.): especie da Pokedex}, de data/FormToSpeciesMapping.c."""
    defs = {}
    for n in ("include/config.h", "include/constants/species.h"):
        defs.update(re.findall(r"^[ \t]*#define[ \t]+(\w+)[ \t]+([\w+\-() \t]+?)[ \t]*(?://.*)?$",
                               open(os.path.join(hg, n), encoding="utf-8").read(), re.M))
    memo = {}

    def val(nome):
        if nome not in memo:
            memo[nome] = eval(re.sub(r"\b[A-Z_]\w*", lambda m: str(val(m.group(0))), defs[nome]))
        return memo[nome]
    fonte = open(os.path.join(hg, "data/FormToSpeciesMapping.c"), encoding="utf-8").read()
    pares = re.findall(r"\[\s*(SPECIES_\w+)\s*-\s*SPECIES_MEGA_START\s*\]\s*=\s*(SPECIES_\w+)", fonte)
    return {val(f): val(b) for f, b in pares if f in defs and b in defs}


class Jogo:
    """Headers e encontros da ROM montada."""

    def __init__(self, rom, cfg_voo, mapas, hg):
        self.rom = rom
        self.formas = formas(hg)
        pos, a9, sec, base = M.interiores(rom, cfg_voo, mapas)
        self.hdr = lambda h: sec.data[base + 24 * h:base + 24 * h + 24]
        self.enc = ndspy.narc.NARC(rom.getFileByName("a/0/3/7")).files
        assert len(self.enc[0]) == TAM_ENC, "formato dos encontros inesperado"
        self.fora = [mapas[m] for m in cfg_voo["ruas"]]
        self.dentro = [h for h in sorted(pos) if h not in self.fora]

    def nome(self, h):
        return self.hdr(h)[18]                                  # mapsec

    def especies(self, h):
        e = self.hdr(h)[0]
        if e >= len(self.enc) or not any(bytes(self.enc[e])[:6]):
            return None
        s = {t: {self.formas.get(v, v) for v in l} for t, l in especies(bytes(self.enc[e])).items()}
        return s if any(s.values()) else None


def retangulos(cfg_voo, mapas, trecho=()):
    """{map header: (x, y, l, a)} no desenho, nas formas que a tela sabe destacar."""
    cidade = {p for c in cfg_voo["cidades"] for p in M.casas_cidade(c)}
    out = {}
    for c in cfg_voo["cidades"]:
        out[mapas[c["mapa"]]] = (c["x"], c["y"], c["l"], c["a"])
    for z in cfg_voo["areas"]:
        out[mapas[z["mapa"]]] = (z["x"], z["y"], z["l"], z["a"])
    for r in cfg_voo["rotas"]:
        t = [t for cam in r["caminhos"] for t in M.trechos(cam, cidade)]
        x, y, l, a = max(t, key=lambda t: t[2] * t[3])          # o trecho mais comprido
        out[mapas[r["mapa"]]] = (x, y, min(l, 6), min(a, 5))
    for m, r in dict(trecho).items():                       # rota comprida: o destaque fica onde ela passa
        out[mapas[m]] = tuple(r)
    return out


def uniao(rets):
    x0, y0 = min(r[0] for r in rets), min(r[1] for r in rets)
    x1, y1 = max(r[0] + r[2] for r in rets), max(r[1] + r[3] for r in rets)
    l, a = x1 - x0, y1 - y0
    # formas do destaque: 1x1..1x5, 2x1, 2x2, 3x1, 3x2, 4x1..6x1
    if l == 1:
        a = min(a, 5)
    else:
        a = min(a, 2 if l <= 3 else 1)
    return x0, y0, min(l, 6), a


def areas(jogo, cfg_voo, cfg, mapas):
    """(fora: [(nome, headers, (x, y, l, a), {periodo: especies})], cavernas: [(nome, header, (x, y), {...})])."""
    ignorar = {mapas[m] for m in cfg["ignorar"]}
    rets = retangulos(cfg_voo, mapas, cfg.get("trecho", {}))
    por_nome = {}
    for h in jogo.fora:
        por_nome.setdefault(jogo.nome(h), []).append(h)
    fora = []
    for nome, hs in por_nome.items():
        com = [h for h in hs if h not in ignorar and jogo.especies(h)]
        if not com:
            continue
        sp = {t: set().union(*(jogo.especies(h)[t] for h in com)) for t in range(3)}
        onde = [rets[h] for h in com if h in rets] or [rets[h] for h in hs if h in rets]
        assert onde, f"mapa com encontro sem lugar no mapa_voo.json: {com}"
        fora.append((nome, com, uniao(onde), sp))
    cavernas = []
    for h in jogo.dentro:
        if h in ignorar or not jogo.especies(h):
            continue
        nome = jogo.nome(h)
        donos = [x for x in jogo.fora if jogo.nome(x) == nome and x in rets]
        assert donos, f"caverna {h} sem lugar no mapa: dar o nome de uma area do mapa_voo.json"
        x, y, l, a = uniao([rets[x] for x in donos])
        sp = {t: set(jogo.especies(h)[t]) for t in range(3)}
        for f in fora:
            if f[0] == nome:
                sp = {t: sp[t] - f[3][t] for t in range(3)}
        cavernas.append((nome, h, (x + (l - 1) // 2, y + (a - 1) // 2), sp))
    return fora, cavernas


def aplica_tabelas(rom, fora, cavernas, ordem_mapas):
    ovs = rom.loadArm9Overlays()
    ov = ovs[OV]
    d = bytearray(ov.data)
    assert ov.ramAddress == RAM
    for end, velho, novo in CODIGO:
        o = end - RAM
        assert d[o:o + len(velho) // 2] == bytes.fromhex(velho), f"overlay 18 inesperado em {end:#x}"
        d[o:o + len(novo) // 2] = bytes.fromhex(novo)
    t_fora = list(struct.unpack_from("<%dH" % N_FORA, d, TAB_FORA - RAM))
    t_cav = list(struct.unpack_from("<%dH" % N_CAVERNA, d, TAB_CAVERNA - RAM))
    assert t_fora[1] == 60 and t_cav[1] == 155, "tabelas de area inesperadas"
    # id de cada area de fora: o do proprio header quando a tabela ja o tem; senao um id de mapa que Lunia nao usa
    usados = {f[1][0] for f in fora}
    livres = [i for i in range(N_FORA - 2, 0, -1) if t_fora[i] not in usados]
    ids = []
    for f in fora:
        h = f[1][0]
        if h in t_fora:
            ids.append(t_fora.index(h))
        else:
            i = livres.pop(0)
            t_fora[i] = h
            ids.append(i)
    ids_cav = list(range(1, len(cavernas) + 1))
    assert len(ids_cav) < N_CAVERNA
    for i, c in zip(ids_cav, cavernas):
        t_cav[i] = c[1]
    struct.pack_into("<%dH" % N_FORA, d, TAB_FORA - RAM, *t_fora)
    struct.pack_into("<%dH" % N_CAVERNA, d, TAB_CAVERNA - RAM, *t_cav)
    # ordem dos nomes na lista (o jogo para se um header nao estiver nela): os de Lunia primeiro
    velha = list(struct.unpack_from("<%dI" % N_ORDEM, d, TAB_ORDEM - RAM))
    todos = [f[1][0] for f in fora] + [c[1] for c in cavernas]
    primeiros = sorted(todos, key=lambda h: ordem_mapas.get(h, 999))
    nova = (primeiros + [h for h in velha if h not in primeiros])[:ORDEM_USADA]
    assert len(primeiros) <= ORDEM_USADA and 2 * M.CEL_N <= 4 * (N_ORDEM - ORDEM_USADA)
    struct.pack_into("<%dI" % ORDEM_USADA, d, TAB_ORDEM - RAM, *nova)
    d[ROSTO - RAM:ROSTO - RAM + len(ROSTO_COD)] = ROSTO_COD
    o101 = ovs[M.OV].data[M.TAB_ROSTO - M.RAM:]
    assert len(o101) == 2 * M.CEL_N, "mapa_voo (tabela do rosto) nao foi aplicado antes"
    d[ROSTO_TAB - RAM:ROSTO_TAB - RAM + len(o101)] = o101
    ov.data = bytes(d)
    rom.files[ov.fileID] = ov.save(compress=False)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(ovs)
    return ids, ids_cav


def aplica_areas(rom, fora, cavernas, ids, ids_cav):
    narc = ndspy.narc.NARC(rom.getFileByName("a/1/3/3"))
    F = narc.files
    passo = (len(F) - 3) // 8
    assert len(F) == 3 + 8 * passo and len(F[1]) == 69 * 36 + 36, "NARC de areas inesperado"
    cav = bytearray(len(F[0]))
    for i, c in zip(ids_cav, cavernas):
        x, y = c[2]
        struct.pack_into("<4B", cav, 4 * i, x, y - 2, 0, 0)
    geo = bytearray(len(F[1]))
    for i in range(69):
        struct.pack_into("<5B", geo, 36 * i, 0, 0, 1, 1, 1)
    for i, f in zip(ids, fora):
        x, y, l, a = f[2]
        assert 0 <= y - 2 and x + l <= 22
        struct.pack_into("<4B32s", geo, 36 * i, x, y - 2, l, a, b"\x01" * (l * a))
    F[0], F[1] = bytes(cav), bytes(geo)
    for sp in range(1, passo):
        for t in range(3):
            for banco, lista in ((t, [i for i, c in zip(ids_cav, cavernas) if sp in c[3][t]]),
                                 (3 + t, [i for i, f in zip(ids, fora) if sp in f[3][t]])):
                F[2 + banco * passo + sp] = struct.pack("<%dI" % (len(lista) + 1), *sorted(lista), 0)
        for banco in (6, 7):
            F[2 + banco * passo + sp] = bytes(4)
    todas = set().union(*(s for x in fora + cavernas for s in x[3].values()))
    assert not todas or max(todas) < passo
    rom.setFileByName("a/1/3/3", narc.save())
    return len(todas)


class Tela:
    """Desenho da area (a/0/6/8): 64x32 casas de pecas 4bpp."""

    def __init__(self, rom):
        self.narc = ndspy.narc.NARC(rom.getFileByName("a/0/6/8"))

        def f(i):
            d = bytes(self.narc.files[i])
            return (bytes(ndspy.lz10.decompress(d)), True) if d[:1] == b"\x10" else (d, False)
        t, _ = f(87)
        n = struct.unpack_from("<I", t, 0x28)[0]
        r = np.frombuffer(t, np.uint8, n, 0x30)
        a = np.empty(n * 2, np.uint8)
        a[0::2], a[1::2] = r & 15, r >> 4
        self.pecas = a.reshape(-1, 8, 8)
        self.scr, self.lz = f(86)
        assert struct.unpack_from("<HH", self.scr, 0x18) == (512, 256), "desenho da area inesperado"
        m = np.frombuffer(self.scr, "<u2", 2048, 0x24)
        self.mapa = np.hstack([m[:1024].reshape(32, 32), m[1024:].reshape(32, 32)]).copy()
        p, _ = f(18)
        c = np.frombuffer(p, "<u2", 256, 0x28).astype(int)
        self.pal = np.stack([(c & 31) * 8, ((c >> 5) & 31) * 8, ((c >> 10) & 31) * 8], 1).astype(np.uint8)

    def pix(self, e):
        a = self.pecas[int(e) & 0x3FF]
        if e & 0x400:
            a = a[:, ::-1]
        if e & 0x800:
            a = a[::-1]
        return a

    def imagem(self, m):
        idx = np.block([[self.pix(e) + 16 * (int(e) >> 12) for e in linha] for linha in m])
        return Image.fromarray(self.pal[idx])

    def grava(self, m):
        dados = np.concatenate([m[:, :32].ravel(), m[:, 32:].ravel()]).astype("<u2").tobytes()
        s = self.scr[:0x24] + dados + self.scr[0x24 + 4096:]
        self.narc.files[86] = bytes(ndspy.lz10.compress(s)) if self.lz else s


CONTORNO, ESTRADA = 1, 10


def desenho(tela, cfg_voo):
    """(mapa 32x64 novo, pixels que nenhuma peca oficial cobre)."""
    viz = M.estradas(cfg_voo)
    cidade = {p for c in cfg_voo["cidades"] for p in M.casas_cidade(c)}
    branco, bloco, cont = M.tracado(cfg_voo, viz, cidade)
    fundo = int(tela.mapa[0, 0])
    listras = tela.pix(fundo)
    cores = {CONTORNO, ESTRADA} | set(np.unique(listras).tolist())
    pool = {}
    for e in sorted({int(v) for v in tela.mapa[:24].ravel()}):
        for f in (0, 0x400, 0x800, 0xC00):
            a = tela.pix(e ^ f)
            if set(np.unique(a).tolist()) <= cores:
                pool.setdefault(a.tobytes(), (e ^ f, a))
    pool = list(pool.values())
    P = np.array([a for _, a in pool])
    m = tela.mapa.copy()
    m[:24] = fundo                                    # as linhas 24..31 nao aparecem e ficam como estao
    erro = 0
    for y in range(M.H):
        for x in range(1, M.W):
            if y + 3 >= 24:
                continue
            cx = (slice(y * 8, y * 8 + 8), slice(x * 8, x * 8 + 8))
            if (x, y) in cidade or not cont[cx].any():
                continue
            g = listras.copy()
            g[cont[cx]] = CONTORNO
            g[branco[cx] & ~bloco[cx]] = ESTRADA
            n = (P != g).sum((1, 2))
            m[y + 3, x - 1] = pool[int(n.argmin())][0]
            erro += int(n.min())
    for c in cfg_voo["cidades"]:                      # blocos de cidade: as casas dos blocos iguais desta tela
        for j, linha in enumerate(M.BLOCOS[(c["l"], c["a"])]):
            for i, (sx, sy) in enumerate(linha):
                m[c["y"] + j + 3, c["x"] + i - 1] = tela.mapa[sy + 3, sx - 1]
                if j == 0 and (c["x"] + i, c["y"] - 1) in cidade:   # outra cidade encostada em cima: a borda entre as duas
                    g = tela.pix(int(tela.mapa[sy + 3, sx - 1])).copy()
                    g[:2] = CONTORNO
                    g[2, 0] = g[2, 7] = CONTORNO
                    todas = [e ^ f for e in {int(v) for v in tela.mapa[:24].ravel()} for f in (0, 0x400, 0x800, 0xC00)]
                    e = min(sorted(todas), key=lambda e: int((tela.pix(e) != g).sum()))
                    m[c["y"] + 3, c["x"] + i - 1] = e
                    erro += int((tela.pix(e) != g).sum())
    return m, erro


def textos(rom_path, rom, hg, rotulo):
    """Rotulo da tela de Area (banco 802) e o nome da Pokedex regional na avaliacao (menus e falas)."""
    aqui = os.path.dirname(os.path.abspath(__file__))
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, os.path.join(aqui, "msg_dump.py"), hg, rom_path, tmp], check=True,
                       capture_output=True)
        chaves = dict(l.strip().split(",") for l in open(os.path.join(tmp, "keys.csv")))
        narc = ndspy.narc.NARC(rom.getFileByName("a/0/2/7"))

        def troca(banco, muda):
            t = os.path.join(tmp, f"{banco}.txt")
            msgs = open(t, encoding="utf-8", newline="").read().split("\r\n")
            muda(msgs)
            open(t, "w", encoding="utf-8", newline="").write("\r\n".join(msgs))
            out = os.path.join(tmp, f"{banco}.bin")
            subprocess.run([os.path.join(hg, "tools", "msgenc"), "-e", "-k", chaves[str(banco)], "-c",
                            os.path.join(hg, "charmap.txt"), t, out], check=True, capture_output=True)
            narc.files[banco] = open(out, "rb").read()

        def area(msgs):
            assert [msgs[i] for i in TXT_REGIOES] == ["JOHTO", "KANTO"], "banco 802 inesperado"
            for i in TXT_REGIOES:
                msgs[i] = rotulo
        troca(TXT_BANCO, area)
        for banco, n in TXT_AVALIACAO:
            def avaliacao(msgs, n=n, banco=banco):
                feitas = 0
                for i, m in enumerate(msgs):
                    msgs[i], k = re.subn(r"Johto( |\\n|\\f|\\r)(?=Pok)", rotulo.capitalize() + r"\1", m)
                    feitas += k
                assert feitas == n, f"banco {banco}: {feitas} 'Johto Pokedex', esperado {n}"
            troca(banco, avaliacao)
        rom.setFileByName("a/0/2/7", narc.save())


def apply(rom_path, hg, voo_json, dex_json):
    cfg_voo = json.load(open(voo_json, encoding="utf-8"))
    cfg = json.load(open(dex_json, encoding="utf-8"))
    mapas = M._mapas(hg)
    rom = ndspy.rom.NintendoDSRom.fromFile(rom_path)
    tela = Tela(rom)
    novo, erro = desenho(tela, cfg_voo)
    tela.grava(novo)
    rom.setFileByName("a/0/6/8", tela.narc.save())
    jogo = Jogo(rom, cfg_voo, mapas, hg)
    fora, cavernas = areas(jogo, cfg_voo, cfg, mapas)
    ordem = {mapas[m]: i for i, m in enumerate(cfg["ordem"])}
    ids, ids_cav = aplica_tabelas(rom, fora, cavernas, ordem)
    n = aplica_areas(rom, fora, cavernas, ids, ids_cav)
    textos(rom_path, rom, hg, cfg["rotulo"])
    rom.saveToFile(rom_path)
    print(f"mapa_dex: {len(fora)} areas de fora, {len(cavernas)} cavernas, {n} especies na natureza "
          f"(desenho: {erro} px sem peca exata) em {os.path.basename(rom_path)}")


def preview(rom_path, voo_json, saida):
    tela = Tela(ndspy.rom.NintendoDSRom.fromFile(rom_path))
    m, erro = desenho(tela, json.load(open(voo_json, encoding="utf-8")))
    tela.imagem(m[:24, :32]).resize((768, 576), 0).save(saida)
    print("px sem peca exata:", erro)


if __name__ == "__main__":
    if len(sys.argv) == 6 and sys.argv[1] == "apply":
        apply(*sys.argv[2:6])
    elif len(sys.argv) == 5 and sys.argv[1] == "preview":
        preview(*sys.argv[2:5])
    else:
        sys.exit(__doc__)
