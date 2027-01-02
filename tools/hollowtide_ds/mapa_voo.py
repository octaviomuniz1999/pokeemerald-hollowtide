#!/usr/bin/env python3
"""Mapa de Lunia na tela de Voar / mapa do Pokegear (HeartGold, overlay 101) — gerado depois do build.

Nada do desenho vai para o git: as pecas (NARC a/1/4/4: 10 = tiles 8bpp, 11 = desenho 64x64 que serve de folha de
pecas) sao lidas da ROM e so o desenho (item 11) e regravado, com as mesmas pecas em outro arranjo.
  - desenho: 47x20 casas em (0,0); 2 casas por celula da matriz na horizontal (x = 2*cx+4) e y = cz+2;
  - cidade nao visitada (cinza) e destaque amarelo: recortes montados em linhas livres do item 11, que as tabelas
    apontam; os recortes que o jogo copia por cima do mapa (tampa de Kanto, ilhas condicionais) sao escritos iguais ao
    proprio mapa, para a copia nao mudar nada;
  - overlay 101 +0xFC32: 100 lugares de 16 bytes (u16 mapa, u8 x, u8 y, u8 l|a<<4, u8 marcador, u8 texto, u8 miniatura,
    4 zeros, u8 x,y do destaque, u8 l,a); +0x10274: 27 pontos de Voar de 14 bytes (u16 mapa do nome, u16 mapa do voo,
    u8 flag, u8 icone, u8 x, u8 z (desenhado em z+2), u8 x,y do cinza, u8 l|a<<4, u8 l|a<<4 do cinza, u8 recuo, u8 0);
  - a posicao do jogador vem do jogo em celulas da matriz; o inicio do mapa (Pokegear e Voar) passa a converter
    x = 2*cx+4. So o desenho muda: o destino do Voar sai da tabela de spawns pelo mapa, nao do cursor (voo.py);
  - map headers dos interiores de Lunia: worldMapX/Y = celula da porta na rua (o HGSS traz os de Johto);
  - textos: banco 273 (rotulos "Johto"/"Kanto" e as descricoes).
Uso: mapa_voo.py apply ROM.nds HG_ENGINE mapa_voo.json     (grava na propria ROM)
     mapa_voo.py preview ROM_SEM_APPLY.nds mapa_voo.json SAIDA.png
"""
import json, os, re, struct, subprocess, sys, tempfile
from collections import Counter
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import ndspy.code, ndspy.lz10, ndspy.narc, ndspy.rom
from matrix import Matrix

W, H = 47, 20                      # casas do desenho que o jogo copia para a tela
OV, RAM = 101, 0x021E7740
TAB_LUGARES, N_LUGARES = 0xFC32, 100
TAB_VOAR, N_VOAR = 0x10274, 27
HDR = 0x020F6BE0                   # map headers no arm9 (24 bytes)
CEL_W, CEL_H, CEL_N = 9, 17, 153   # celulas da matriz principal que o mapa cobre (casa 2x+4, z+2)
TAB_ROSTO = 0x021FB300             # fim do overlay 101: CEL_N casas (x, y) do rosto
INI_MAPA = ((0x021E7A08, 5), (0x021EDA18, 4))        # (inicio do trecho, registrador do app)
TXT_BANCO, TXT_PRIMEIRA = 273, 10

# indices de cor do desenho oficial
MAR3, MAR2, MAR1 = 38, 39, 40
AREIA, VERDE, BEIRA = 25, 28, 29
MORRO1, MORRO2, MORRO3, MORRO4 = 26, 25, 24, 23
TERRENO = {23, 24, 25, 26, 28, 29, 38, 39, 40}
CONTORNO, BRANCO = 16, 10
VERMELHOS = {4: 20, 3: 9, 2: 49}   # cidade visitada -> cinza
AMARELO, BORDA = 44, 47
SEM_VOO = 11                       # verde dos blocos de lugar sem voo (National Park, ruinas) no desenho oficial

# recortes oficiais (x, y, l, a na folha)
ENFEITES = {"montanha": (24, 8, 3, 2), "arvores": (15, 0, 2, 2), "arvore": (13, 1, 2, 1)}
BLOCOS = {(1, 1): [[(21, 14)]], (1, 2): [[(5, 12)], [(5, 13)]], (2, 1): [[(16, 14), (17, 14)]],
          (2, 2): [[(37, 9), (38, 9)], [(37, 10), (38, 10)]],
          (3, 2): [[(9, 12), (10, 12), (11, 12)], [(9, 13), (10, 13), (11, 13)]]}


class Arte:
    def __init__(self, rom):
        self.narc = ndspy.narc.NARC(bytes(rom.getFileByName("a/1/4/4")))

        def f(i):
            d = bytes(self.narc.files[i])
            return bytes(ndspy.lz10.decompress(d)) if d[:1] == b"\x10" else d
        t = f(10)
        assert t[:4] == b"RGCN"
        self.tiles = np.frombuffer(t, np.uint8, struct.unpack_from("<I", t, 0x28)[0], 0x30).reshape(-1, 8, 8)
        s = f(11)
        assert s[:4] == b"RCSN" and struct.unpack_from("<HH", s, 0x18) == (512, 512), "desenho do mapa inesperado"
        self.folha = np.frombuffer(s, "<u2", 4096, 0x24).reshape(64, 64).copy()
        self.scr = s
        # casas montadas com pedacos oficiais ganham numeros depois do ultimo do item 10; compacta() as leva depois
        # para pecas que o desenho novo nao usa (o item 11 e o unico desenho de 8 bpp, o unico que usa o item 10)
        self.n_item = len(self.tiles)
        self.tiles = self.tiles.copy()
        self.tiles_lz = bytes(self.narc.files[10])[:1] == b"\x10"
        p = f(63)
        c = np.frombuffer(p, "<u2", 256, 0x28).astype(int)
        self.pal = np.stack([(c & 31) * 8, ((c >> 5) & 31) * 8, ((c >> 10) & 31) * 8], 1).astype(np.uint8)

    def pix(self, e):
        t = self.tiles[e & 0x3FF]
        if e & 0x400:
            t = t[:, ::-1]
        if e & 0x800:
            t = t[::-1, :]
        return t

    def nova(self, px):
        """Entrada para uma casa montada com pedacos oficiais: a peca igual, se existe (com espelhamentos), ou uma
        peca nova."""
        for f in (0, 0x400, 0x800, 0xC00):
            t = self.tiles
            t = t[:, :, ::-1] if f & 0x400 else t
            t = t[:, ::-1] if f & 0x800 else t
            i = np.flatnonzero((t == px).all((1, 2)))
            if len(i):
                return int(i[0]) | f
        assert len(self.tiles) < 1024, "casas montadas demais"
        self.tiles = np.concatenate([self.tiles, px[None]])
        return len(self.tiles) - 1

    def compacta(self, folha):
        """Leva as pecas novas usadas no desenho final para numeros do item 10 que ele nao usa; devolve o desenho."""
        folha = folha.copy()
        ids = folha & 0x3FF
        usadas = set(ids.ravel().tolist())
        vagas = [i for i in range(1, self.n_item) if i not in usadas]
        novas = sorted(i for i in usadas if i >= self.n_item)
        assert len(novas) <= len(vagas), f"{len(novas)} pecas novas para {len(vagas)} vagas"
        tiles = self.tiles[:self.n_item].copy()
        for velho, novo in zip(novas, vagas):
            tiles[novo] = self.tiles[velho]
            folha[ids == velho] = (folha[ids == velho] & 0xFC00) | novo
        self.tiles = tiles
        return folha

    def grava_tiles(self):
        d = bytes(self.narc.files[10])
        d = bytes(ndspy.lz10.decompress(d)) if self.tiles_lz else d
        d = d[:0x30] + self.tiles.tobytes() + d[0x30 + self.tiles.size:]
        self.narc.files[10] = bytes(ndspy.lz10.compress(d)) if self.tiles_lz else d

    def monta(self, m):
        return np.block([[self.pix(int(e)) for e in linha] for linha in m])

    def pool(self, regioes, cores=None):
        """[(entrada, pixels)] sem repetir, com os 4 espelhamentos, das casas das regioes (x0, y0, x1, y1)."""
        vistos = {}
        for x0, y0, x1, y1 in regioes:
            for y in range(y0, y1):
                for x in range(x0, x1):
                    for f in (0, 0x400, 0x800, 0xC00):
                        e = int(self.folha[y, x]) ^ f
                        a = self.pix(e)
                        if cores is None or set(np.unique(a).tolist()) <= cores:
                            vistos.setdefault(a.tobytes(), (e, a))
        return list(vistos.values())


def _dil(m, n):
    for i in range(n):
        s = m.copy()
        s[1:] |= m[:-1]; s[:-1] |= m[1:]; s[:, 1:] |= m[:, :-1]; s[:, :-1] |= m[:, 1:]
        if i % 2:
            s[1:, 1:] |= m[:-1, :-1]; s[:-1, :-1] |= m[1:, 1:]; s[1:, :-1] |= m[:-1, 1:]; s[:-1, 1:] |= m[1:, :-1]
        m = s
    return m


def _redondo(m, r):
    pad = 24
    p = np.pad(m, pad, mode="edge")
    b = Image.fromarray((p * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))
    return (np.array(b) > 127)[pad:-pad, pad:-pad]


def _formas(lista):
    """Mascara (160x376) de formas em casas: ["elipse"|"ret", x0, y0, x1, y1] ou ["poli", [x, y], ...]."""
    im = Image.new("L", (W * 8, H * 8), 0)
    d = ImageDraw.Draw(im)
    for f in lista:
        if f[0] == "poli":
            d.polygon([(x * 8, y * 8) for x, y in f[1:]], fill=255)
        else:
            box = [v * 8 for v in f[1:5]]
            if f[0] == "elipse":
                d.ellipse(box, fill=255)
            else:
                d.rounded_rectangle(box, radius=8, fill=255)
    return np.array(im) > 0


def _mascara(casas):
    m = np.zeros((H * 8, W * 8), bool)
    for x, y in casas:
        m[y * 8:y * 8 + 8, x * 8:x * 8 + 8] = True
    return m


def casas_cidade(c):
    return [(c["x"] + i, c["y"] + j) for j in range(c["a"]) for i in range(c["l"])]


def casas_rota(caminho):
    out = [tuple(caminho[0])]
    for (x0, y0), (x1, y1) in zip(caminho, caminho[1:]):
        assert x0 == x1 or y0 == y1, f"trecho inclinado: {caminho}"
        dx, dy = (x1 > x0) - (x1 < x0), (y1 > y0) - (y1 < y0)
        while (x0, y0) != (x1, y1):
            x0, y0 = x0 + dx, y0 + dy
            out.append((x0, y0))
    return out


def estradas(cfg):
    """{casa: {N,L,S,O}} a partir dos caminhos das rotas e das ligacoes."""
    viz = {}
    for r in cfg["rotas"] + cfg.get("ligacoes", []):
        for cam in r["caminhos"]:
            c = casas_rota(cam)
            for p in c:
                viz.setdefault(p, set())
            for p, q in zip(c, c[1:]):
                d = (q[0] - p[0], q[1] - p[1])
                viz[p].add({(1, 0): "L", (-1, 0): "O", (0, 1): "S", (0, -1): "N"}[d])
                viz[q].add({(1, 0): "O", (-1, 0): "L", (0, 1): "N", (0, -1): "S"}[d])
    return viz


def alvo_terreno(cfg, viz):
    """Contorno pedido, em pixels: grama de um tom so, mar (litoral a leste e o lago) com a mesma beirada em toda
    parte, e a ilha. Sem faixas de morro: as serras sao so a montanha sobre a grama (enfeites)."""
    cidade = {p for c in cfg["cidades"] for p in casas_cidade(c)}
    secas = set(viz) | {p for c in cfg["cidades"] if not c.get("agua") for p in casas_cidade(c)}
    chao = _dil(_mascara(secas), 3)
    mar = _redondo(_formas(cfg["mar"]) | _formas(cfg.get("lagos", [])), 3.0) & ~chao
    mar = _redondo(mar, 1.5)

    def dist(m, n):
        d = np.full(m.shape, n)
        cur = m.copy()
        d[cur] = 0
        for i in range(1, n):
            nx = _dil(cur, 2) & _dil(cur, 1) if i % 2 == 0 else _dil(cur, 1)
            d[nx & ~cur] = i
            cur = nx
        return d

    fora = dist(~mar, 12)                             # dentro do mar: distancia da terra
    t = np.full(mar.shape, VERDE, np.uint8)
    t[~mar & (dist(mar, 4) <= 2)] = AREIA
    t[mar] = MAR3
    t[mar & (fora <= 7)] = MAR2
    t[mar & (fora <= 3)] = MAR1
    return t, cidade


def desencontro(a, b):
    """Pixels de uma borda que nao tem a mesma cor do outro lado (com folga de 1 px, para os contornos inclinados).
    a, b: (..., 8) indices de cor."""
    def sem_par(p, q):
        igual = p == q
        igual[..., 1:] |= p[..., 1:] == q[..., :-1]
        igual[..., :-1] |= p[..., :-1] == q[..., 1:]
        return ~igual
    return (sem_par(a, b) | sem_par(b, a)).sum(-1)


def pares_oficiais(arte):
    """{(peca_a, peca_b)} em pixels: a a esquerda de b, e a em cima de b, no desenho oficial (e espelhados)."""
    horiz, vert = set(), set()
    for x0, x1 in ((0, W), (48, 58)):
        m = arte.folha[:H, x0:x1]
        for y in range(H):
            for x in range(x1 - x0):
                a = arte.pix(int(m[y, x]))
                if x + 1 < x1 - x0:
                    b = arte.pix(int(m[y, x + 1]))
                    for f, g in ((a, b), (a[::-1], b[::-1]), (b[:, ::-1], a[:, ::-1]), (b[::-1, ::-1], a[::-1, ::-1])):
                        horiz.add((f.tobytes(), g.tobytes()))
                if y + 1 < H:
                    b = arte.pix(int(m[y + 1, x]))
                    for f, g in ((a, b), (a[:, ::-1], b[:, ::-1]), (b[::-1], a[::-1]), (b[::-1, ::-1], a[::-1, ::-1])):
                        vert.add((f.tobytes(), g.tobytes()))
    return horiz, vert


COSTA = {AREIA, MORRO1, VERDE, MAR1, MAR2, MAR3}   # cores das pecas de litoral (grama de um tom, sem morro)
TENTATIVAS, PASSOS, NOS = 12, 4000, 4000


def compativeis(arte, A):
    """(h, v): h[i, j] = a peca j pode ficar a direita da i; v[i, j] = embaixo. So quando o par aparece assim no desenho
    oficial ou as duas bordas tem exatamente as mesmas cores."""
    pix = {a.tobytes(): i for i, a in enumerate(A)}
    h = (A[:, :, 7][:, None, :] == A[:, :, 0][None, :, :]).all(-1)
    v = (A[:, 7][:, None, :] == A[:, 0][None, :, :]).all(-1)
    for m, par in zip((h, v), pares_oficiais(arte)):
        for x, y in par:
            if x in pix and y in pix:
                m[pix[x], pix[y]] = True
    return h, v


def pinta_terreno(arte, alvo, fixos, escondidas=()):
    """Casa a casa com pecas oficiais, com encaixe obrigatorio (compativeis). Longe do litoral a casa e lisa (grama ou
    mar aberto); no litoral, busca com propagacao de restricoes, a peca mais parecida com o contorno primeiro, em varias
    tentativas; fica a de menor diferenca. Nao ha remendo: se nenhuma tentativa fecha, o programa para."""
    pool = arte.pool([(0, 0, W, H), (48, 0, 58, H)], COSTA)
    ents = [e for e, _ in pool]
    A = [a for _, a in pool]
    A = np.array(A)
    lisa = {c: next(i for i, a in enumerate(A) if (a == c).all()) for c in (VERDE, MAR3)}
    h, v = compativeis(arte, A)
    rgb = arte.pal.astype(np.float32) / 255
    AR, TR = rgb[A], rgb[alvo]
    casa = lambda x, y: (slice(y * 8, y * 8 + 8), slice(x * 8, x * 8 + 8))

    def liso(x, y):
        """Cor lisa se a casa pedida e toda de mar aberto (sem manchas em volta da ilha), ou se ela e as oito em volta
        sao toda de uma cor so."""
        if (alvo[y * 8:y * 8 + 8, x * 8:x * 8 + 8] == MAR3).all():
            return MAR3
        a = alvo[max(0, y - 1) * 8:(y + 2) * 8, max(0, x - 1) * 8:(x + 2) * 8]
        c = int(alvo[y * 8 + 4, x * 8 + 4])
        return c if c in lisa and (a == c).all() else None

    sai = [[None] * W for _ in range(H)]
    n = len(A)
    unario, livres = {}, []
    for y in range(H):
        for x in range(W):
            if (x, y) in escondidas:                   # coberta por um bloco de cidade: nao pede encaixe
                sai[y][x] = ents[lisa[VERDE]]
                continue
            if (x, y) in fixos:
                sai[y][x] = fixos[(x, y)]
                continue
            c = liso(x, y)
            if c is not None:
                sai[y][x] = ents[lisa[c]]
                continue
            g = alvo[casa(x, y)]                       # onde o pedido e liso, desvio pesa mais (sem manchas)
            unario[(x, y)] = ((AR - TR[casa(x, y)]) ** 2).sum((1, 2, 3))
            livres.append((x, y))
    base = {p: np.ones(n, bool) for p in livres}
    viz = {p: [] for p in livres}
    for x, y in livres:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if not (0 <= q[0] < W and 0 <= q[1] < H) or q in escondidas:
                continue
            m = h if dy == 0 else v
            rel = m if dx + dy > 0 else m.T            # rel[meu, dele]
            if q in base:
                viz[(x, y)].append((q, rel))
            else:                                      # montanha: ja vem sobre a grama lisa
                i = lisa[VERDE] if q in fixos else ents.index(sai[q[1]][q[0]])
                base[(x, y)] &= rel[:, i]

    def propaga(dom, fila):
        while fila:
            p = fila.pop()
            for q, rel in viz[p]:
                novo = dom[q] & rel[dom[p]].any(0)
                if novo.sum() != dom[q].sum():
                    if not novo.any():
                        return False
                    dom[q] = novo
                    fila.add(q)
        return True

    assert propaga(base, set(livres)), "nenhum encaixe oficial fecha o contorno pedido"

    def janela(sel, casas):
        """Refaz as casas de uma janela, com o resto parado, pela melhor combinacao que encaixa (busca com poda)."""
        dom = {}
        for p in casas:
            ok = base[p].copy()
            for q, rel in viz[p]:
                if q not in casas:
                    ok &= rel[:, sel[q]]
            dom[p] = ok
        atual = sum(float(unario[p][sel[p]]) for p in casas)
        melhor = [atual - 1e-6, None]
        nos = [0]

        def desce(k, dom, custo, escolha):
            if k == len(casas):
                melhor[0], melhor[1] = custo - 1e-6, dict(escolha)
                return
            p = casas[k]
            resto = casas[k + 1:]
            piso = sum(float(unario[q][dom[q]].min()) for q in resto)
            idx = np.flatnonzero(dom[p])
            for i in idx[np.argsort(unario[p][idx], kind="stable")]:
                c = custo + float(unario[p][i])
                nos[0] += 1
                if c + piso >= melhor[0] or nos[0] > NOS:
                    return
                d = dict(dom)
                vazio = False
                for q, rel in viz[p]:
                    if q in resto:
                        d[q] = d[q] & rel[i]
                        vazio |= not d[q].any()
                if not vazio:
                    escolha[p] = int(i)
                    desce(k + 1, d, c, escolha)
        desce(0, dom, 0.0, {})
        if melhor[1]:
            sel.update(melhor[1])
        return bool(melhor[1])

    def melhora(sel, rng):
        for _ in range(4):
            mudou = False
            for l, a in ((2, 2), (3, 2), (2, 3), (3, 3)):
                cantos = sorted({(x - i, y - j) for x, y in livres for i in range(l) for j in range(a)})
                for x, y in cantos:
                    casas = [(x + i, y + j) for j in range(a) for i in range(l) if (x + i, y + j) in sel]
                    if casas and any(unario[p][sel[p]] > 0.5 for p in casas):
                        mudou |= janela(sel, casas)
            if not mudou:
                break
    melhor, melhor_custo = None, np.inf
    rng = np.random.default_rng(1)
    for tentativa in range(TENTATIVAS):
        dom = dict(base)
        passos = [0]
        ruido = {p: unario[p] + (rng.random(n) * 1.5 * (tentativa > 0)) for p in livres}

        def busca(dom, custo):
            abertas = [p for p in livres if dom[p].sum() > 1]
            if not abertas:
                return dom
            # a casa em que errar custa mais: a maior diferenca entre a melhor e a segunda melhor peca possivel
            def arrependimento(p):
                c = np.partition(unario[p][dom[p]], 1)
                return c[1] - c[0]
            p = max(abertas, key=arrependimento)
            idx = np.flatnonzero(dom[p])
            for i in idx[np.argsort(ruido[p][idx], kind="stable")][:6]:
                passos[0] += 1
                if passos[0] > PASSOS:
                    return None
                d = dict(dom)
                d[p] = np.zeros(n, bool)
                d[p][i] = True
                if propaga(d, {p}):
                    r = busca(d, custo)
                    if r is not None:
                        return r
            return None
        r = busca(dom, 0)
        if r is None:
            continue
        sel = {p: int(np.flatnonzero(r[p])[0]) for p in livres}
        melhora(sel, rng)
        custo = sum(float(unario[p][sel[p]]) for p in livres)
        if custo < melhor_custo:
            melhor, melhor_custo = sel, custo
    assert melhor is not None, "a busca nao fechou o litoral"
    for (x, y), i in melhor.items():
        sai[y][x] = ents[i]
    return sai


def enfeite(arte, nome):
    """Recorte oficial posto sobre a grama lisa: so o desenho (montanha) fica; o chao dele vira a grama do mapa e a
    sombra, o verde escuro. Devolve as entradas (a, l)."""
    sx, sy, l, a = ENFEITES[nome]
    px = np.block([[arte.pix(int(arte.folha[sy + j, sx + i])) for i in range(l)] for j in range(a)]).copy()
    if nome == "montanha":
        px[np.isin(px, [MORRO1])] = BEIRA
        px[np.isin(px, [MORRO2, MORRO3, MORRO4])] = VERDE
    return [[arte.nova(px[j * 8:j * 8 + 8, i * 8:i * 8 + 8]) for i in range(l)] for j in range(a)]


def desenho(arte, cfg):
    viz = estradas(cfg)
    alvo, cidade = alvo_terreno(cfg, viz)
    fixos, montadas = {}, {}
    for nome, x, y in cfg.get("enfeites", []):
        if nome not in montadas:
            montadas[nome] = enfeite(arte, nome)
        for j, linha in enumerate(montadas[nome]):
            for i, e in enumerate(linha):
                p = (x + i, y + j)
                assert 0 <= p[0] < W and 0 <= p[1] < H and p not in viz and p not in cidade and p not in fixos, \
                    f"enfeite {nome} em ({x},{y}) encosta em estrada/cidade/outro"
                fixos[p] = e                              # o contorno pedido nao muda: em volta fica grama lisa
    ilhas = {p for c in cfg["cidades"] if c.get("agua") for p in casas_cidade(c)}   # o bloco cobre a casa
    mapa = pinta_terreno(arte, alvo, fixos, ilhas)
    fundo = arte.monta(mapa)
    # estradas e contornos: alvo em pixels (contorno de 2 px, miolo branco) e a peca oficial mais proxima
    branco, bloco, cont = tracado(cfg, viz, cidade)
    meta = fundo.copy()
    meta[cont] = CONTORNO
    meta[branco & ~bloco] = BRANCO
    pecas = arte.pool([(0, 0, W, H)], TERRENO | {CONTORNO, BRANCO, 30, 31})
    P = np.array([a for _, a in pecas])
    tipo = lambda a: np.where(a == CONTORNO, 1, np.where(a == BRANCO, 2, 0))
    Pt = tipo(P)
    rgb = arte.pal.astype(np.float32) / 255
    PR = rgb[P]
    for y in range(H):
        for x in range(W):
            cx = (slice(y * 8, y * 8 + 8), slice(x * 8, x * 8 + 8))
            if (x, y) in cidade or not cont[cx].any():
                continue
            g = meta[cx]
            gt = tipo(g)
            c = (Pt != gt).sum((1, 2)) * 4.0 + (((PR - rgb[g]) ** 2).sum(3) * ((gt == 0) & (Pt == 0))).sum((1, 2))
            melhor = pecas[int(c.argmin())]
            if ((tipo(melhor[1]) != gt).any() or (melhor[1][gt == 0] != g[gt == 0]).any()):
                mapa[y][x] = arte.nova(g.astype(np.uint8))   # nenhuma peca igual: contorno oficial sobre o terreno dali
            else:
                mapa[y][x] = melhor[0]
    for c in cfg["cidades"]:
        for j, linha in enumerate(BLOCOS[(c["l"], c["a"])]):
            for i, (sx, sy) in enumerate(linha):
                e = int(arte.folha[sy, sx])
                px = arte.pix(e).copy()
                if not c.get("voar"):                     # lugar sem voo: o verde dos lugares sem voo do HeartGold
                    px[np.isin(px, list(VERMELHOS))] = SEM_VOO
                if (c["x"] + i, c["y"] + j - 1) in cidade and j == 0:   # outra cidade encostada em cima: a mesma borda
                    px[:2] = CONTORNO
                    px[2, 0] = px[2, 7] = CONTORNO
                if (px != arte.pix(e)).any():
                    e = arte.nova(px)
                mapa[c["y"] + j][c["x"] + i] = e
    return np.array(mapa, dtype=np.uint16), viz, cidade


def tracado(cfg, viz, cidade):
    """(miolo branco das estradas, blocos das cidades, contorno de 2 px em volta dos dois): mascaras em pixels do
    desenho. Usado tambem pela tela de Area da Pokedex (mapa_dex.py), que tem o mesmo tracado."""
    branco = np.zeros((H * 8, W * 8), bool)
    for (x, y), d in viz.items():
        X, Y = x * 8, y * 8
        bracos = {"N": (slice(Y, Y + 6), slice(X + 2, X + 6)), "S": (slice(Y + 2, Y + 8), slice(X + 2, X + 6)),
                  "O": (slice(Y + 2, Y + 6), slice(X, X + 6)), "L": (slice(Y + 2, Y + 6), slice(X + 2, X + 8))}
        for k in d:
            branco[bracos[k]] = True
    bloco = _mascara(cidade)
    # borda do bloco como no oficial: 2 px nas casas vizinhas, dando a volta inteira, e 1 px em cada canto; a estrada
    # para na borda, nao entra no vermelho
    anel = np.zeros_like(bloco)
    for eixo in (0, 1):
        for n in (-2, -1, 1, 2):
            anel |= np.roll(bloco, n, eixo)
    branco &= ~(bloco | anel)
    cantos = np.zeros_like(bloco)
    for dy in (-1, 1):
        for dx in (-1, 1):
            cantos |= np.roll(bloco, (dy, dx), (0, 1))
    return branco, bloco, (_dil(branco, 2) | anel | cantos | bloco)


class Folha:
    """Monta o item 11: o mapa em (0,0) e os recortes nas casas livres."""

    def __init__(self, arte, mapa):
        vazio = next(int(e) for e in arte.folha[32:64].ravel() if not arte.pix(int(e)).any())
        self.vazio = vazio
        self.m = np.full((64, 64), vazio, np.uint16)
        self.livre = np.ones((64, 64), bool)
        self.livre[:H, :W + 1] = False
        self.m[:H, :W] = mapa
        # tampas que o jogo copia sobre o mapa (Kanto escondido) e ilhas condicionais: iguais ao proprio mapa
        for (sx, sy), (dx, dy, l, a) in (((48, 0), (22, 0, 6, 20)), ((54, 0), (29, 0, 3, 20)),
                                         ((48, 27), (1, 9, 5, 6)), ((41, 20), (1, 9, 5, 6)), ((41, 27), (1, 9, 5, 6)),
                                         ((55, 20), (19, 1, 3, 4)), ((55, 24), (24, 15, 3, 3))):
            assert self.livre[sy:sy + a, sx:sx + l].all()
            self.m[sy:sy + a, sx:sx + l] = mapa[dy:dy + a, dx:dx + l]
            self.livre[sy:sy + a, sx:sx + l] = False

    def guarda(self, rec):
        a, l = rec.shape
        for y in range(64 - a + 1):
            for x in range(64 - l + 1):
                if self.livre[y:y + a, x:x + l].all():
                    self.m[y:y + a, x:x + l] = rec
                    self.livre[y:y + a, x:x + l] = False
                    return x, y
        raise ValueError(f"sem espaco na folha do mapa para um recorte {l}x{a}")


def recorte_cinza(arte, mapa, c, pool):
    rec = mapa[c["y"] - 1:c["y"] + c["a"] + 1, c["x"] - 1:c["x"] + c["l"] + 1].copy()
    dentro = np.zeros((rec.shape[0] * 8, rec.shape[1] * 8), bool)
    dentro[8:-8, 8:-8] = True
    P = np.array([a for _, a in pool])
    erro = 0
    for j in range(rec.shape[0]):
        for i in range(rec.shape[1]):
            a = arte.pix(int(rec[j, i])).copy()
            d = dentro[j * 8:j * 8 + 8, i * 8:i * 8 + 8]
            if not (d.any() and np.isin(a, list(VERMELHOS)).any()):
                continue
            for v, g in VERMELHOS.items():
                a[(a == v) & d] = g
            n = (P != a).sum((1, 2))
            rec[j, i] = pool[int(n.argmin())][0]
            erro += int(n.min())
    return rec, erro


def recorte_amarelo(arte, mapa, x, y, l, a, miolo, pool):
    """Destaque (camada de cima, 0 = transparente): amarelo sobre o miolo (bloco ou estrada), borda vermelha no
    contorno encostado nele. miolo: mascara da tela inteira."""
    pix = arte.monta(mapa)
    alvo = np.zeros_like(pix)
    alvo[(pix == CONTORNO) & _dil(miolo, 2)] = BORDA
    alvo[miolo] = AMARELO
    P = np.array([a_ for _, a_ in pool])
    rec = np.zeros((a, l), np.uint16)
    for j in range(a):
        for i in range(l):
            g = alvo[(y + j) * 8:(y + j) * 8 + 8, (x + i) * 8:(x + i) * 8 + 8]
            rec[j, i] = pool[int(((P != g).sum((1, 2)) + 2 * ((P == 0) != (g == 0)).sum((1, 2))).argmin())][0]
    return rec


def trechos(caminho, fora):
    """Retangulos (x, y, l, a) de um caminho, sem as casas das cidades, com no maximo 8 casas."""
    out = []
    feito = set()
    for p0, p1 in zip(caminho, caminho[1:]):
        c = [p for p in casas_rota([p0, p1]) if p not in fora and p not in feito]
        feito.update(c)
        c.sort()
        bloco = []
        for p in c + [None]:
            if bloco and (p is None or len(bloco) == 8 or abs(p[0] - bloco[-1][0]) + abs(p[1] - bloco[-1][1]) != 1):
                xs, ys = [q[0] for q in bloco], [q[1] for q in bloco]
                out.append((min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1))
                bloco = []
            if p is not None:
                bloco.append(p)
    return out


def monta_tudo(arte, cfg, mapas):
    """(folha 64x64, lugares [16 bytes], voar {mapa: (x, z, cinza...)}, textos, relatorio)."""
    mapa, viz, cidade = desenho(arte, cfg)
    folha = Folha(arte, mapa)
    pool_cinza = arte.pool([(0, 0, W, 32)])
    pool_amarelo = arte.pool([(0, 32, 64, 64)], {0, AMARELO, BORDA})
    textos = []

    def texto(t):
        if not t:
            return 9                                  # a mensagem em branco do original
        t = t.replace("\n", "\\n")
        if t not in textos:
            textos.append(t)
        return TXT_PRIMEIRA + textos.index(t)

    # marcador (x, y em px) por forma, como no original
    marc = {(1, 1): 0x00, (2, 1): 0x04, (1, 2): 0x40, (2, 2): 0x44, (3, 2): 0x48}
    lugares, voar, cinza_erro = [], {}, 0
    for c in cfg["cidades"]:
        x, y, l, a = c["x"], c["y"], c["l"], c["a"]
        hl, ha = l + 2, a + 2
        am = recorte_amarelo(arte, mapa, x - 1, y - 1, hl, ha, _mascara(casas_cidade(c)), pool_amarelo)
        hx, hy = folha.guarda(am)
        lugares.append(struct.pack("<HBBBBBB4xBBBB", mapas[c["mapa"]], x, y, l | a << 4, marc.get((l, a), 0),
                                   texto(c.get("texto")), 0, hx, hy, hl, ha))
        if c.get("voar"):
            rec, erro = recorte_cinza(arte, mapa, c, pool_cinza)
            cinza_erro += erro
            gx, gy = folha.guarda(rec)
            voar[mapas[c["mapa"]]] = (x, y - 2, gx, gy, l | a << 4, hl | ha << 4, 0x11)
    # as areas de enfeite com nome (montanha) entram antes das rotas: a primeira que cobre a casa vale
    for z in cfg.get("areas", []):
        x, y, l, a = z["x"], z["y"], z["l"], z["a"]
        hx, hy = folha.guarda(np.full((a, l), folha.vazio, np.uint16))
        lugares.append(struct.pack("<HBBBBBB4xBBBB", mapas[z["mapa"]], x, y, l | a << 4, 0, texto(z.get("texto")), 0,
                                   hx, hy, l, a))
    for r in cfg["rotas"]:
        for cam in r["caminhos"]:
            for x, y, l, a in trechos(cam, cidade):
                branco = np.zeros((H * 8, W * 8), bool)
                branco[y * 8:(y + a) * 8, x * 8:(x + l) * 8] = True
                branco &= arte.monta(mapa) == BRANCO
                am = recorte_amarelo(arte, mapa, x, y, l, a, branco, pool_amarelo)
                hx, hy = folha.guarda(am)
                lugares.append(struct.pack("<HBBBBBB4xBBBB", mapas[r["mapa"]], x, y, l | a << 4,
                                           marc.get((min(l, 2), min(a, 2)), 0), texto(r.get("texto")), 0, hx, hy, l, a))
    assert len(lugares) <= N_LUGARES, f"{len(lugares)} lugares > {N_LUGARES}"
    return folha.m, mapa, lugares, voar, textos, cinza_erro


def _mapas(hg):
    return {k: int(v) for k, v in re.findall(r"#define\s+(MAP_\w+)\s+(\d+)",
                                              open(os.path.join(hg, "include/constants/maps.h")).read())}


def codigo_inicio(reg):
    """Troca a leitura da posicao do jogador no inicio do mapa (registradores iguais; 84 bytes) por uma que le a casa do
    rosto na tabela de casas_rosto (no fim do overlay):
        r0 = args; r1 = celula cz*9+cx (fora da matriz: 0); r1 = TAB_ROSTO[r1] (x | y<<8);
        r3 = app+0x108; [r3+4] = args[16]; [r3+6] = args[7]; [r3] = [r3+8] = x; [r3+2] = [r3+10] = y; b fim; nops."""
    ldr = 0x6900 | reg << 3                                              # ldr r0, [reg, #16]
    ins = [ldr, 0x6A00, 0x3022, 0x7841, 0x2309, 0x4359, 0x7800, 0x1809,  # r1 = cz*9 + cx
           0x2900 | CEL_N, 0xD300, 0x2100, 0x0049,
           0x480A, 0x5A41,                                               # r1 = TAB_ROSTO[r1]
           0x2321, 0x00DB, 0x1800 | 3 << 6 | reg << 3 | 3,               # r3 = reg + 0x108
           ldr, 0x6A00, 0x8A00, 0x8098,                                  # [+0x10c] = args[16]
           ldr, 0x6A00, 0x79C0, 0x80D8,                                  # [+0x10e] = args[7]
           0x0608, 0x0E00, 0x8018, 0x8118,                               # x
           0x0A08, 0x8058, 0x8158]                                       # y
    assert len(ins) == 32
    ins += [0xE008, 0x46C0]                                              # b fim; alinhamento
    ins += [TAB_ROSTO & 0xFFFF, TAB_ROSTO >> 16]                         # literal (+68)
    ins += [0x46C0] * (42 - len(ins))
    return struct.pack("<%dH" % len(ins), *ins)


def casas_rosto(rom, lugares):
    """Onde o rosto do jogador aparece, por celula da matriz principal (9x17): a casa 2x+4, z+2 quando ela esta dentro de
    um lugar com o nome do mapa da celula; senao a casa desse nome mais proxima (distancia ao centro da celula, que
    ocupa 2x1 casas). Mapa sem lugar com nome fica na casa 2x+4, z+2."""
    m = Matrix(ndspy.narc.NARC(rom.getFileByName("a/0/4/1")).files[0])
    sec = secoes(rom)
    casas = {}
    for e in lugares:
        h, x, y, la = struct.unpack_from("<HBBB", e)
        casas.setdefault(sec(h), set()).update((x + i, y + j) for i in range(la & 15) for j in range(la >> 4))
    tab = []
    for cz in range(CEL_H):
        for cx in range(CEL_W):
            casa = (2 * cx + 4, cz + 2)
            alvo = casas.get(sec(m.headers[cz * m.w + cx]))
            if alvo and casa not in alvo:
                casa = min(alvo, key=lambda q: ((q[0] - casa[0] - .5) ** 2 + (q[1] - casa[1]) ** 2,
                                                abs(q[0] - casa[0]), q[1], q[0]))
            tab.append(casa)
    return tab


def secoes(rom):
    """header -> nome (map section) lido dos map headers do arm9."""
    a9 = rom.loadArm9()
    sec = next(s for s in a9.sections if s.ramAddress <= HDR < s.ramAddress + len(s.data))
    return lambda h: sec.data[HDR - sec.ramAddress + 24 * h + 18]


def aplica_overlay(rom, lugares, voar):
    ovs = rom.loadArm9Overlays()
    ov = ovs[OV]
    d = bytearray(ov.data)
    assert ov.ramAddress == RAM and struct.unpack_from("<H", d, TAB_LUGARES)[0] == 521, \
        "overlay 101 inesperado (mapa_voo aplicado duas vezes?)"
    for end, reg in INI_MAPA:
        o = end - RAM
        assert struct.unpack_from("<H", d, o)[0] == (0x6900 | reg << 3) and d[o + 4] == 0x22, "inicio do mapa mudou"
        d[o:o + 84] = codigo_inicio(reg)
    assert len(d) == TAB_ROSTO - RAM and ov.bssSize == 0, "overlay 101 mudou de tamanho"
    tab = casas_rosto(rom, lugares)
    for i in range(N_LUGARES):
        e = lugares[i] if i < len(lugares) else struct.pack("<HBBBBBB8x", 0xFFFF, 0, 0, 0, 0, 9, 0)
        d[TAB_LUGARES + 16 * i:TAB_LUGARES + 16 * i + 16] = e
    usados = set()
    for i in range(N_VOAR):
        o = TAB_VOAR + 14 * i
        m1, m2, flag, icone = struct.unpack_from("<HHBB", d, o)
        if m1 in voar:
            usados.add(m1)
            x, z, gx, gy, forma, formag, recuo = voar[m1]
            struct.pack_into("<BBBBBBBB", d, o + 6, x, z, gx, gy, forma, formag, recuo, 0)
            if icone == 255:                           # Liga: com 255 o jogo nao desenha o cinza de "nao visitada"
                d[o + 5] = 0
        else:                                          # cidade de Johto/Kanto: fora do desenho, sem icone nem cinza
            struct.pack_into("<BBBBBBBBB", d, o + 5, 255, 62, 0, 0, 0, 0, 0, 0, 0)
    assert usados == set(voar), f"cidades sem entrada na tabela de Voar: {set(voar) - usados}"
    # a tabela do rosto entra no fim do overlay: nenhum outro overlay comeca ali e o 101 nao tem bss
    d += b"".join(struct.pack("<BB", x, y) for x, y in tab)
    ov.data = bytes(d)
    ov.ramSize = len(d)
    rom.files[ov.fileID] = ov.save(compress=False)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(ovs)


def interiores(rom, cfg, mapas):
    """{header: (x, y)}: celula da porta na rua de cada interior alcancado a partir das ruas de Lunia."""
    a9 = rom.loadArm9()
    sec = next(s for s in a9.sections if s.ramAddress <= HDR < s.ramAddress + len(s.data))
    base = HDR - sec.ramAddress
    evs = ndspy.narc.NARC(rom.getFileByName("a/0/3/2")).files

    def campos(h):
        return (struct.unpack_from("<H", sec.data, base + 24 * h + 4)[0],
                struct.unpack_from("<H", sec.data, base + 24 * h + 16)[0])

    def warps(h):
        _, e = campos(h)
        d = bytes(evs[e])
        p = 0
        for tam in (0x14, 0x20):
            p += 4 + struct.unpack_from("<I", d, p)[0] * tam
        n = struct.unpack_from("<I", d, p)[0]
        return [struct.unpack_from("<HHH", d, p + 4 + 12 * i) for i in range(n)]

    ruas = [mapas[m] for m in cfg["ruas"]]
    pos, fila = {}, []
    for h in ruas:
        for x, z, dest in warps(h):
            if dest < 540 and campos(dest)[0] != 0 and x // 32 < 9 and z // 32 < 17:   # so portas dentro de Lunia
                fila.append((dest, (x // 32, z // 32)))
    while fila:
        h, p = fila.pop(0)
        if h in pos:
            continue
        pos[h] = p
        for _, _, dest in warps(h):
            if dest < 540 and campos(dest)[0] != 0 and dest not in pos:
                fila.append((dest, p))
    return pos, a9, sec, base


def aplica_headers(rom, cfg, mapas):
    pos, a9, sec, base = interiores(rom, cfg, mapas)
    pos.update({mapas[m]: tuple(p) for m, p in cfg.get("interiores", {}).items()})
    d = bytearray(sec.data)
    for h, (x, y) in pos.items():
        assert 0 <= x < 9 and 0 <= y < 17, f"porta fora de Lunia: header {h} -> {(x, y)}"
        o = base + 24 * h + 2
        v = struct.unpack_from("<H", d, o)[0]
        struct.pack_into("<H", d, o, (v & 0xF) | x << 4 | y << 10)
    sec.data = bytes(d)
    rom.arm9 = a9.save()
    return len(pos)


def aplica_textos(rom_path, rom, hg, textos, rotulo):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "msg_dump.py"),
                        hg, rom_path, tmp], check=True, capture_output=True)
        t = os.path.join(tmp, f"{TXT_BANCO}.txt")
        msgs = open(t, encoding="utf-8", newline="").read().split("\r\n")
        assert msgs[1] == "Johto", "banco 273 inesperado"
        msgs[0] = msgs[1] = rotulo
        msgs[TXT_PRIMEIRA:TXT_PRIMEIRA + len(textos)] = textos
        open(t, "w", encoding="utf-8", newline="").write("\r\n".join(msgs))
        key = dict(l.strip().split(",") for l in open(os.path.join(tmp, "keys.csv")))[str(TXT_BANCO)]
        out = os.path.join(tmp, "m.bin")
        subprocess.run([os.path.join(hg, "tools", "msgenc"), "-e", "-k", key, "-c", os.path.join(hg, "charmap.txt"),
                        t, out], check=True, capture_output=True)
        narc = ndspy.narc.NARC(rom.getFileByName("a/0/2/7"))
        narc.files[TXT_BANCO] = open(out, "rb").read()
        rom.setFileByName("a/0/2/7", narc.save())


def apply(rom_path, hg, json_path):
    cfg = json.load(open(json_path, encoding="utf-8"))
    mapas = _mapas(hg)
    rom = ndspy.rom.NintendoDSRom.fromFile(rom_path)
    arte = Arte(rom)
    folha, _, lugares, voar, textos, erro = monta_tudo(arte, cfg, mapas)
    aplica_textos(rom_path, rom, hg, textos, cfg["rotulo"])
    folha = arte.compacta(folha)
    arte.narc.files[11] = arte.scr[:0x24] + folha.astype("<u2").tobytes() + arte.scr[0x24 + 8192:]
    arte.grava_tiles()
    rom.setFileByName("a/1/4/4", arte.narc.save())
    aplica_overlay(rom, lugares, voar)
    n = aplica_headers(rom, cfg, mapas)
    rom.saveToFile(rom_path)
    print(f"mapa_voo: {len(lugares)} lugares, {len(voar)} pontos de Voar, {len(textos)} descricoes, {n} interiores "
          f"(cinza: {erro} px fora) em {os.path.basename(rom_path)}")


def preview(rom_path, json_path, saida):
    cfg = json.load(open(json_path, encoding="utf-8"))
    arte = Arte(ndspy.rom.NintendoDSRom.fromFile(rom_path))
    mapa = desenho(arte, cfg)[0]
    Image.fromarray(arte.pal[arte.monta(mapa)]).save(saida)


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "apply":
        apply(sys.argv[2], sys.argv[3], sys.argv[4])
    elif len(sys.argv) == 5 and sys.argv[1] == "preview":
        preview(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        sys.exit(__doc__)
