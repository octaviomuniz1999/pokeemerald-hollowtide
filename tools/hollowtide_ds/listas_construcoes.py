#!/usr/bin/env python3
"""Listas de construcoes por regiao andavel (23/12; defeito do diretor: "todas as construcoes estao invisiveis").

O HeartGold carrega a lista de construcoes da area (header -> area a/0/4/2 -> lista a/0/4/3, texturas a/0/7/0) so quando
o campo e montado: warp, CONTINUE, volta de luta ou da mochila. Cruzar a divisa andando troca nome, musica e NPCs, mas a
lista continua a de antes, e um modelo que nao esta nela vira o da vaga 0 (pedacos laranja). Entao a lista carregada em
qualquer tile tem de ter todo modelo que se ve de qualquer tile alcancavel andando dali, sem warp.

Mundo(rom) le a matriz 0 da ROM pronta e calcula:
- regioes: tiles ligados pela colisao, so por terra; a agua (Surf) entra em regioes_mar, a parte;
- visiveis(tiles): construcoes que a camera mostra (9 tiles para os lados, 10 para o norte, 7 para o sul, contados ate a
  caixa do modelo, nao ate o ponto dele; ao sul soma a altura, que sobe na tela);
- chao_da_regiao(tiles): texturas de chao dos blocos vistos; o conjunto de chao da area (a/0/4/4) tem a mesma regra da
  lista, e a peca que ele nao tem fica branca.
Uso: listas_construcoes.py ROM            (tabela por regiao e por lista: o que falta e o que sobra)
"""
import collections, os, struct, sys
sys.path.insert(0, os.path.dirname(__file__))
import ndspy.narc, ndspy.rom
from hgss_catalog import HDR
from land_data import Land
from matrix import Matrix
import lunia_mundo as L
import mar, nsbmd, nsbtx

OESTE_LESTE, NORTE, SUL = 9, 10, 7                            # alcance da camera a partir do jogador, em tiles
AGUA = range(0x10, 0x1A)
MINIMO = 20                                                    # regiao menor que isto e resto preso entre bloqueios


def caixa(b):
    """Caixa do modelo em tiles (x0, x1, y1, z0, z1), do cabecalho do nsbmd (NNSG3dResMdlInfo: boxX..boxD, boxPosScale)."""
    i = b.find(b"MDL0")
    n = b[i + 9]
    tam = struct.unpack_from("<H", b, i + 8 + 2)[0]
    dados = i + 8 + tam - 16 * n - 4 * n                       # no fim do dicionario: 4 bytes por modelo e os nomes (16)
    m = i + struct.unpack_from("<I", b, dados)[0]
    x, y, z, w, h, d = struct.unpack_from("<6h", b, m + 0x14 + 0x18)
    esc = struct.unpack_from("<i", b, m + 0x14 + 0x24)[0] / 4096
    f = lambda v: v / 4096 * esc / 16
    return f(x), f(x + w), f(y + h), f(z), f(z + d)


def fundo(b):
    """min(z - altura) do modelo, em tiles: quanto ao sul ele comeca a aparecer. Sai dos vertices, porque o cume do telhado fica no
    meio da casa e nao no fundo da caixa (a casa de portao da Passway, 25/12: caixa -9,4, vertices -7,0); se os vertices nao
    refazem a caixa (modelo com matrizes proprias), vale a caixa."""
    x0, x1, y1, z0, z1 = caixa(b)
    i = b.find(b"MDL0")
    m = i + struct.unpack("<I", nsbmd.read_dict(b, i + 8)[1][0])[0]
    formas = m + struct.unpack_from("<I", b, m + 12)[0]
    f = struct.unpack_from("<i", b, m + 28)[0] / 4096 / 4096 / 16
    vs = []
    for d in nsbmd.read_dict(b, formas)[1]:
        h = formas + struct.unpack("<I", d)[0]
        ofs, n = struct.unpack_from("<II", b, h + 8)
        vs += [(x * f, y * f, z * f) for p in nsbmd.polygons(nsbmd.decode_dl(b[h + ofs:h + ofs + n])) for x, y, z, *_ in p["v"]]
    X, Y, Z = zip(*vs)
    igual = all(abs(p - q) < 0.15 for p, q in zip((min(X), max(X), max(Y), min(Z), max(Z)), (x0, x1, y1, z0, z1)))
    return min(z - y for _, y, z in vs) if igual else z0 - y1


class Mundo:
    def __init__(self, rom_path):
        r = ndspy.rom.NintendoDSRom.fromFile(rom_path)
        N = lambda p: ndspy.narc.NARC(r.getFileByName(p)).files
        a9 = r.loadArm9()
        s = next(x for x in a9.sections if x.ramAddress <= HDR < x.ramAddress + len(x.data))
        self._h, self._b = s.data, HDR - s.ramAddress
        self.areas, self.listas, self.tex, self.chao, self.bm = N("a/0/4/2"), N("a/0/4/3"), N("a/0/7/0"), N("a/0/4/4"), N("a/0/4/0")
        self.anim = N("a/1/0/7")                              # animacoes de cada modelo: tipo no byte 1
        self.m = Matrix(N("a/0/4/1")[0])
        lands = N("a/0/6/5")
        self.hdr, self.perm, self.objs, self.blocos, self._mat = {}, {}, [], {}, {}
        self.alturas, self.portas = [], set()                 # altura (tiles) de cada construcao de objs; tiles de porta de casa
        caixas = {}
        for c in L.CELLS:
            k = c[1] * self.m.w + c[0]
            ld = Land(lands[self.m.land[k]])
            self.hdr[c] = self.m.headers[k]
            self.blocos[c] = ld.rest[:ld.sizes[2]]
            for i, p in enumerate(ld.perms):
                if p & 0xFF == 0x69:
                    self.portas.add((c[0] * 32 + i % 32, c[1] * 32 + i // 32))
                if not p & 0x8000:
                    self.perm[(c[0] * 32 + i % 32, c[1] * 32 + i // 32)] = p & 0xFF
            for o in ld.objs:
                md, x, y, z = Land.describe(o)
                if md not in caixas:
                    caixas[md] = caixa(bytes(self.bm[md]))
                self.objs.append((md, c[0] * 32 + x, c[1] * 32 + z, caixas[md]))
                self.alturas.append(y)

    def area(self, header):
        return self._h[self._b + 24 * header + 1]

    def lista(self, header):
        return self.lista_da_area(self.area(header))

    def lista_da_area(self, area):
        return struct.unpack_from("<H", self.areas[area])[0]

    def area_em(self, t):
        """Area que o jogo monta com o jogador no tile: a do header, menos na agua que o gancho do mar troca (mar.py)."""
        h = self.header(t)
        return mar.area_do_tile(h, t[0], t[1], self.area(h))

    def modelos(self, lista):
        f = self.listas[lista]
        n = struct.unpack_from("<H", f)[0]
        return list(struct.unpack_from(f"<{n}H", f, 2))

    def header(self, t):
        return self.hdr[(t[0] // 32, t[1] // 32)]

    def regioes(self, tiles, corta=None):
        """Componentes ligados de um conjunto de tiles; corta(a, b) = True impede o passo entre dois tiles."""
        vistos, out = set(), []
        for t in sorted(tiles):
            if t in vistos:
                continue
            q = [t]; vistos.add(t)
            for u in q:
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    v = (u[0] + dx, u[1] + dz)
                    if v in tiles and v not in vistos and not (corta and corta(u, v)):
                        vistos.add(v); q.append(v)
            if len(q) >= MINIMO:
                out.append(q)
        return sorted(out, key=len, reverse=True)

    def terra(self):
        return {t for t, b in self.perm.items() if b not in AGUA}

    def visiveis(self, tiles):
        """{modelo: (x, z) de um exemplar} visto de algum dos tiles."""
        T, out = set(tiles), {}
        for md, x, z, (x0, x1, y1, z0, z1) in self.objs:
            if md in out:
                continue
            xa, xb = int(x + x0 - OESTE_LESTE), int(x + x1 + OESTE_LESTE)
            za, zb = int(z + z0 - y1 - SUL), int(z + z1 + NORTE)
            if any((i, j) in T for j in range(za, zb + 1) for i in range(xa, xb + 1)):
                out[md] = (round(x, 1), round(z, 1))
        return out

    def chao_da_regiao(self, tiles):
        """{('t' ou 'p', nome): celula} das texturas e paletas de chao dos blocos que a camera alcanca (por celula)."""
        cel = {((x + dx) // 32, (z + dz) // 32) for x, z in tiles for dx in (-OESTE_LESTE, OESTE_LESTE) for dz in (-NORTE, SUL)}
        out = {}
        for c in sorted(cel & set(self.blocos)):
            for k in self._materiais(c):
                out.setdefault(k, c)
        return out

    def _materiais(self, c):
        """Nomes de textura e de paleta que o modelo do bloco liga (dicionarios do conjunto de materiais do nsbmd)."""
        if c not in self._mat:
            b = self.blocos[c]
            i = b.find(b"MDL0")
            mod = i + struct.unpack("<I", nsbmd.read_dict(b, i + 8)[1][0])[0]
            mats = mod + struct.unpack_from("<I", b, mod + 8)[0]
            dt, dp = struct.unpack_from("<HH", b, mats)
            self._mat[c] = {("t", n) for n in nsbmd.read_dict(b, mats + dt)[0]} | {("p", n) for n in nsbmd.read_dict(b, mats + dp)[0]}
        return self._mat[c]

    def conjunto_chao(self, area):
        """Texturas e paletas do conjunto de chao (a/0/4/4) da area."""
        _, t = nsbtx.parse_file(bytes(self.chao[struct.unpack_from("<2H", self.areas[area])[1]]))
        return {("t", n) for n, _ in t.tex} | {("p", n) for n, _ in t.pal}

    def dia_e_noite(self, ms):
        """Modelos com animacao de dia e noite (a/1/0/7, tipo 8: postes e predios com luz; 4 animacoes cada)."""
        return [x for x in ms if self.anim[x][1] == 8]

    def bytes_modelos(self, ms):
        return sum(len(self.bm[m]) for m in ms)


def lugar(t):
    """Mapa do desenho (pelas origens) onde cai o tile."""
    from qa_visual import TAM
    for k, (w, h) in TAM.items():
        if k in L.ORIGENS:
            x0, z0 = L.gba(k, 0, 0)
            if x0 <= t[0] < x0 + w and z0 <= t[1] < z0 + h:
                return k
    return "mar/borda"


def main(rom_path):
    m = Mundo(rom_path)
    for q in m.regioes(m.terra()):
        vis = m.visiveis(q)
        print(f"\nregiao de {len(q)} tiles: {', '.join(k for k, _ in collections.Counter(map(lugar, q)).most_common())}")
        print(f"  {len(vis)} modelos visiveis, {m.bytes_modelos(vis)} bytes: {sorted(vis)}")
        for k, n in collections.Counter(m.lista_da_area(m.area_em(t)) for t in q).most_common():
            l = set(m.modelos(k))
            print(f"  lista {k} ({n} tiles, {len(l)} modelos, {m.bytes_modelos(l)} bytes, texturas {len(m.tex[k])}): "
                  f"faltam {sorted(set(vis) - l)}; sobram {sorted(l - set(vis))}")


if __name__ == "__main__":
    main(sys.argv[1])
