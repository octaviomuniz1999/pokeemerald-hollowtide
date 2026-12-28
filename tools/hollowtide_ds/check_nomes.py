#!/usr/bin/env python3
"""Nome do lugar em todos os mapas a que se chega em Lunia (25/12; o Centro da Passway salvava como "Lavender Town").

O nome vem do MAPSEC do header (byte +18) e do texto 279 da ROM. Ele aparece na placa ao cruzar uma divisa, na tela de
SAVE, em "encontrado em" e no telefone. Le da ROM pronta:
 - fora: os headers das celulas do desenho a que se chega de Dawnmere (a pe, com Surf ou por uma porta);
 - dentro: os interiores alcancados pelas portas, pelas escadas e pelos `warp` dos scripts (trem, Liga, complexo).
Acusa:
 1. um nome que nao e de Lunia (fora de data/place_names.json e de IGUAIS, os que ja serviam como estao no HGSS);
 2. um interior com o nome de outro lugar: vale o do lugar onde esta a porta; andar de cima e sala de dentro levam o do
    predio. LUGAR guarda as excecoes: casas de portao e portas que caem na celula do header vizinho.
Uso: check_nomes.py ROM [--lista]   (HG ou --hg PASTA: hg-engine, pelo charmap.txt e pelos nomes; sai com 1 se acusar algo)
"""
import json, os, re, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

INICIO = (75, 30)                                        # a frente da porta da casa do jogador, em Dawnmere
IGUAIS = {"Route 12", "Pokémon League"}                  # MAPSEC_ROUTE_12 e MAPSEC_POKEMON_LEAGUE (as salas da Liga)
LUGAR = {                                                # header: (nome, por que nao e o da celula da porta)
    97: ("Route 4", "casa de portao entre Ferralia e a Route 4: leva o nome da rota, como no HGSS"),
    101: ("Route 3", "casa de portao entre a Route 3 e Ferralia"),
    142: ("Storm Mountain", "casa de portao entre a Passway e a Storm Trail"),
    493: ("Route 9", "casa de portao entre a Passway e a Route 9"),
    363: ("Pillarton City", "casa de Pillarton com a porta na celula da Route 5"),
    436: ("Passway Village", "casa da Passway com a porta na celula da Route 8"),
    477: ("Passway Village", "casa da Passway com a porta na celula da Route 8"),
    481: ("Horizon City", "casa de Horizon com a porta na celula da Route 7"),
    526: ("Marine Cave", "o epilogo, de onde se sai para o cume (nome do GBA; DECISOES 17/12)"),
}
WARP, PREDIO = 176, (4, 5)                               # comando de script; tipo do header que nunca mostra a placa


def textos(dados, charmap):
    """Mensagens de um arquivo de a/0/2/7 (so letras: o que basta para nomes de lugar)."""
    n, chave = struct.unpack_from("<HH", dados, 0)
    out = []
    for i in range(1, n + 1):
        k = chave * 765 * i & 0xFFFF
        pos, tam = (v ^ (k | k << 16) for v in struct.unpack_from("<II", dados, 4 + 8 * (i - 1)))
        k, s = 0x91BD3 * i & 0xFFFF, ""
        for c in struct.unpack_from(f"<{tam}H", dados, pos):
            c ^= k; k = k + 0x493D & 0xFFFF
            if c == 0xFFFF:
                break
            s += charmap.get(c, "?")
        out.append(s)
    return out


class Mapas:
    def __init__(self, rom, hg):
        import ndspy.narc, ndspy.rom
        import divisas as D, lunia_mundo as L
        self.w, self.cel = D.Mundo(rom), set(L.CELLS)
        r = ndspy.rom.NintendoDSRom.fromFile(rom)
        self.scripts = ndspy.narc.NARC(r.getFileByName("a/0/1/2")).files
        cm = {int(a, 16): b for a, b in re.findall(r"^([0-9A-F]{4})=(.)$", open(os.path.join(hg, "charmap.txt"), encoding="utf-8").read(), re.M)}
        self.nomes = textos(ndspy.narc.NARC(r.getFileByName("a/0/2/7")).files[279], cm)

    def campo(self, h, off):
        return struct.unpack_from("<H", self.w.hd, self.w.b + 24 * h + off)[0]

    def mapsec(self, h): return self.campo(h, 18) & 0xFF
    def nome(self, h): return self.nomes[self.mapsec(h)]
    def tipo(self, h): return self.campo(h, 20) >> 8 & 0xF
    def existe(self, h): return 0 < h < 540

    def warps(self, h):
        """[(x, z, header, warp de chegada)]"""
        e, p = self.w.evs[self.campo(h, 16)], 0
        for tam in (0x14, 0x20):
            p += 4 + struct.unpack_from("<I", e, p)[0] * tam
        return [struct.unpack_from("<4H", e, p + 4 + 12 * i) for i in range(struct.unpack_from("<I", e, p)[0])]

    def warps_de_script(self, h):
        """`warp MAPA, n, x, z, lado` com valores escritos no script do mapa: [(header, x, z)]"""
        s, o = bytes(self.scripts[self.campo(h, 6)]), []
        for i in range(len(s) - 11):
            op, m, n, x, z, lado = struct.unpack_from("<6H", s, i)
            if op == WARP and self.existe(m) and n < 32 and x < 2048 and z < 2048 and lado < 4:
                o.append((m, x, z))
        return o

    def alcancaveis(self):
        """{header: None (fora) ou (header de onde se entra, x, z, "porta" ou "script")}, na ordem em que se chega."""
        w, vis, chao = self.w, {}, set()
        fora = {w.header(x * 32, z * 32) for x, z in self.cel} - {None}
        portas = {(x, z): (h, d, n) for h in fora for x, z, d, n in self.warps(h) if w.header(x, z) == h}
        fila = []

        def anda(x, z):
            q = [(x, z)]
            for t in q:
                h = w.header(*t) if (t[0] // 32, t[1] // 32) in self.cel else None
                if t in chao or h is None or (t not in portas and t != (x, z) and w.perm(*t) & 0x8000):
                    continue
                chao.add(t)
                if h not in vis:
                    vis[h] = None; fila.append(h)
                if t in portas:
                    d, n = portas[t][1:]
                    chega(d, n, (h, *t, "porta"))
                if t not in portas or t == (x, z):
                    q += [(t[0] + a, t[1] + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]

        def chega(m, n, de, tile=None):
            if not self.existe(m):                       # 0xFFF/0xFFFF: "voltar ao mapa anterior"
                return
            if self.campo(m, 4) == 0:                    # matriz 0: de volta ao mundo
                ws = self.warps(m) if tile is None else []
                saidas.append(tile or (ws[n][:2] if n < len(ws) else None))
            elif m not in vis:
                vis[m] = de; fila.append(m)

        saidas = [INICIO]
        while saidas or fila:
            if saidas:
                t = saidas.pop()
                if t:
                    anda(*t)
                continue
            h = fila.pop(0)
            if vis[h] is not None:
                for x, z, d, n in self.warps(h):
                    chega(d, n, (h, x, z, "porta"))
            for m, x, z in self.warps_de_script(h):
                chega(m, 0, (h, x, z, "script"), (x, z))
        return vis


def main(rom, hg, lista=False):
    m = Mapas(rom, hg)
    ids = {int(v): k for k, v in re.findall(r"\.equ (MAP_\w+), (\d+)", open(os.path.join(hg, "asm/include/maps.inc")).read())}
    aqui = os.path.dirname(os.path.abspath(__file__))
    lunia = set(json.load(open(os.path.join(aqui, "../../hollowtide_ds/data/place_names.json"))).values()) | IGUAIS
    vis, certo, falhas = m.alcancaveis(), {}, 0
    for h, de in vis.items():
        certo[h] = LUGAR[h][0] if h in LUGAR else m.nome(h) if de is None else certo.get(de[0]) or m.nome(de[0])
        n = m.nome(h)
        erro = "nome do HGSS" if n not in lunia else f"devia ser {certo[h]}" if n != certo[h] else None
        falhas += erro is not None
        if erro or lista:
            print(f"{h:3} {ids.get(h, '?'):16} {n:16} {'fora' if de is None else 'de %d (%d,%d) %s' % de:24} {erro or 'ok'}")
    for h in LUGAR.keys() - vis.keys():
        falhas += 1
        print(f"{h:3} {ids.get(h, '?'):16} esta em LUGAR e nao se chega a ele: tirar da lista")
    fora = sum(v is None for v in vis.values())
    print(f"{fora} mapas de fora e {len(vis) - fora} de dentro, {len({m.nome(h) for h in vis})} nomes")
    print("RESULTADO check_nomes:", "ok" if not falhas else f"FALHOU ({falhas})")
    return falhas


if __name__ == "__main__":
    a = sys.argv[1:]
    hg_ = a[a.index("--hg") + 1] if "--hg" in a else os.environ.get("HG", "")
    sys.exit(1 if main(a[0], hg_, "--lista" in a) else 0)
