#!/usr/bin/env python3
"""Teste do mapa de Lunia na tela de Voar / Pokegear (mapa_voo.py), na ROM de conteudo + provas/visual.

1. Voar de cada um dos pontos de partida (rua de Dawnmere, Passway, Pillarton, Route 12, ilha da Liga, o leste e o sul
   de Horizon): o mapa abre com o rosto e o cursor na casa do jogador (tabela de mapa_voo.casas_rosto); B fecha e volta.
2. Passar o cursor por todos os lugares da tabela (captura de cada um).
3. Voar para os 10 destinos pelo mapa (cursor + A), conferindo o lugar de chegada contra a tabela de spawns.
4. Dentro de casa e no Centro o Voar nao abre.
O Pokegear (que o jogo nao entrega) foi testado a parte, com a flag e o cartao postos so no teste.
0. Os nomes caem so sobre o que esta desenhado; e o rosto, em todo tile andavel de Lunia, cai numa casa com o nome do
   lugar (a 2x+4, z+2 quando ela ja tem o nome; senao a mais proxima), no mapa de Voar/Pokegear e na area da Pokedex.\nUso: qa_mapa_voo.py ROM ESTADO_DO_QUARTO PASTA [--so partidas|lugares|voos|dentro]
"""
import json, os, struct, sys
sys.path.insert(0, os.path.dirname(__file__))
import lunia_mundo as L
import voo as V
from qa_visual import Visita, PADRAO, folha

HG = os.environ.get("HG", "/home/user/blurosie/hg-engine")
HDR = 0x020F6BE0
CHECA_FLAG = 0x02066930                                    # ponto de Voar visitado? (so no teste: sempre sim)
CFG = json.load(open(os.path.join(L.REPO, "hollowtide_ds/patches/content/mapa_voo.json")))
NOMES = {"MAP_T20": ("Dawnmere", 1), "MAP_T21": ("Harvestvale", 2), "MAP_T26": ("Breezeport", 7),
         "MAP_T25": ("Ferralia", 6), "MAP_T06": ("Tradepost", 18), "MAP_T04": ("Serenia", 16),
         "MAP_T07": ("Horizon", 19), "MAP_T09": ("Tidemouth", 21), "MAP_T11": ("Voltara", 23), "MAP_T10": ("Liga", 22)}


TAB_ROSTO, CEL_W, CEL_N = 0x021FB300, 9, 153              # mapa_voo: casa do rosto por celula, no fim do overlay 101


def rosto_em_lugar(rom_path):
    """Varre todos os tiles andaveis de Lunia e le, na ROM pronta, a casa do rosto. Devolve (ok, {celula: casa})."""
    import ndspy.narc, ndspy.rom
    import mapa_voo as M
    import mapa_dex as D
    from land_data import Land
    from matrix import Matrix
    rom = ndspy.rom.NintendoDSRom.fromFile(rom_path)
    ovs = rom.loadArm9Overlays()
    d, dex = ovs[M.OV].data, ovs[D.OV].data
    tab = d[TAB_ROSTO - M.RAM:]
    assert len(tab) == 2 * CEL_N, "overlay 101 sem a tabela do rosto"
    m = Matrix(ndspy.narc.NARC(rom.getFileByName("a/0/4/1")).files[0])
    lands = ndspy.narc.NARC(rom.getFileByName("a/0/6/5")).files
    sec = M.secoes(rom)
    nomes = {}
    for i in range(M.N_LUGARES):
        h, x, y, la = struct.unpack_from("<HBBB", d, M.TAB_LUGARES + 16 * i)
        if h != 0xFFFF:
            nomes.setdefault(sec(h), set()).update((x + a, y + b) for a in range(la & 15) for b in range(la >> 4))
    casas, tiles, mudadas, erros = {}, 0, 0, []
    for cz in range(CEL_N // CEL_W):
        for cx in range(CEL_W):
            i = cz * CEL_W + cx
            casa_ = casas[cx, cz] = (tab[2 * i], tab[2 * i + 1])
            h, land = m.headers[cz * m.w + cx], m.land[cz * m.w + cx]
            andaveis = sum(1 for q in Land(lands[land]).perms if not q & 0x8000) if land < len(lands) else 0
            if not andaveis:
                continue
            tiles += andaveis
            alvo = nomes.get(sec(h), set())
            antiga = (2 * cx + 4, cz + 2)
            mudadas += casa_ != antiga
            perto = lambda q: (q[0] - antiga[0] - .5) ** 2 + (q[1] - antiga[1]) ** 2
            if casa_ not in alvo or (antiga in alvo and casa_ != antiga) or \
                    (antiga not in alvo and perto(casa_) > min(map(perto, alvo))):
                erros.append((cx, cz, h, casa_))
    igual = bytes(dex[D.ROSTO_TAB - D.RAM:D.ROSTO_TAB - D.RAM + len(tab)]) == bytes(tab)
    codigo = bytes(dex[D.ROSTO - D.RAM:D.ROSTO - D.RAM + len(D.ROSTO_COD)]) == D.ROSTO_COD and \
        all(bytes(dex[e - D.RAM:e - D.RAM + len(n) // 2]) == bytes.fromhex(n) for e, _, n in D.CODIGO)
    fora = [c for c in casas if c[0] >= CEL_W]
    ok = not erros and not fora and igual and codigo and tiles > 0
    print(f"rosto x nomes: {tiles} tiles andaveis, {mudadas} celulas com o rosto trazido para o lugar; "
          f"sem nome certo {erros or 'nenhum'}; tabela da Pokedex {'igual' if igual else 'DIFERENTE'}, "
          f"codigo {'ok' if codigo else 'FALHOU'}")
    return ok, casas


def escolhe(d, mapa, x, z):
    """No mapa de Voar aberto em (x,z), leva o cursor da casa do jogador ao bloco da cidade (mapa_voo.json) e aperta A."""
    c = next(c for c in CFG["cidades"] if c["mapa"] == mapa)
    i = TAB_ROSTO + 2 * (z // 32 * CEL_W + x // 32)
    de = (d.emu.memory.unsigned.read_byte(i), d.emu.memory.unsigned.read_byte(i + 1))
    para = (min(max(de[0], c["x"]), c["x"] + c["l"] - 1), min(max(de[1], c["y"]), c["y"] + c["a"] - 1))
    for tecla, n in (("RIGHT", para[0] - de[0]), ("LEFT", de[0] - para[0]), ("DOWN", para[1] - de[1]), ("UP", de[1] - para[1])):
        for _ in range(n):
            d.press(tecla, 4, 12)
    d.wait(30)
    d.press("A", 6, 60)                                      # escolhe: o jogo pergunta se e para voar


# fim do trecho de mapa_voo.codigo_inicio (antes do "b"): r3 aponta para a casa do jogador no mapa aberto
ABRIU = tuple(a + 0x40 for a in (0x021E7A08, 0x021EDA18))


def lugares_no_desenho(rom_path):
    """Cada caixa com nome cai inteira sobre o que esta desenhado (bloco, estrada ou montanha), e toda casa de estrada
    ou de cidade tem caixa: nao ha nome sobre grama vazia."""
    import ndspy.rom
    import mapa_voo as M
    rom = ndspy.rom.NintendoDSRom.fromFile(rom_path)
    arte = M.Arte(rom)
    d = rom.loadArm9Overlays()[M.OV].data
    liso = {M.VERDE, M.MAR3}
    cobertas, erros = set(), []
    for i in range(M.N_LUGARES):
        h, x, y, forma = struct.unpack_from("<HBBB", d, M.TAB_LUGARES + 16 * i)
        if h == 0xFFFF:
            continue
        for cx in range(x, x + (forma & 15)):
            for cy in range(y, y + (forma >> 4)):
                cobertas.add((cx, cy))
                if set(arte.pix(int(arte.folha[cy, cx])).ravel().tolist()) <= liso:
                    erros.append((h, cx, cy))
    cidade = {p for c in CFG["cidades"] for p in M.casas_cidade(c)}
    faltam = sorted((set(M.estradas(CFG)) | cidade) - cobertas)
    print(f"lugares x desenho: {len(cobertas)} casas com nome; sobre chao liso {erros or 'nenhuma'}; "
          f"desenhadas sem nome {faltam or 'nenhuma'}")
    return not erros and not faltam


class Teste:
    def __init__(self, rom, estado, pasta):
        import ndspy.rom
        self.v = Visita(rom, estado, pasta)
        self.d, self.pasta = self.v.d, pasta
        self.rom = rom
        a9 = ndspy.rom.NintendoDSRom.fromFile(rom).loadArm9().sections[0]
        self.hdr = bytes(a9.data[HDR - a9.ramAddress:HDR - a9.ramAddress + 24 * 540])
        self.mapas = {}
        import re
        for k, n in re.findall(r"#define\s+(MAP_\w+)\s+(\d+)", open(os.path.join(HG, "include/constants/maps.h")).read()):
            self.mapas[k] = int(n)

    def foto(self, nome):
        self.d.emu.screenshot().save(f"{self.pasta}/{nome}.png")
        return f"{self.pasta}/{nome}.png"

    def ir(self, x, z, mapa=None, extra=(), bruto=b"", voo=True):
        """Warp com o Tyranitar sabendo Fly, a insignia e o menu ligado (como o qa_voo); voo=False: so o menu, sem insignia."""
        d = self.d
        d.load(self.v.pc); d.wait(2)
        for k, b in enumerate(self.hdr):                    # o estado salvo e de antes: headers da ROM testada
            d.emu.memory.write_byte(HDR + k, b)
        d.press("A", 4, 4)
        ram = bytes(d.emu.memory.unsigned[0x02000000:0x02400000])
        i = ram.find(PADRAO)
        assert i >= 0
        h = mapa if mapa is not None else self.v.hdr(x, z)
        ops = ([139, 0x8004, 1, 19, 295, 4] if voo else []) + [v for f in (106, 283, 285, 286) + tuple(extra) for v in (30, f)] + [176, h]
        cod = bruto + struct.pack("<%dH" % len(ops), *ops) + \
            struct.pack("<5H", 0, x, z, 1, 97) + struct.pack("<H", 2)
        for k, b in enumerate(cod):
            d.emu.memory.write_byte(0x02000000 + i + k, b)
        for _ in range(40):
            d.wait(15)
            if d.where() and d.where()[1:] == (x, z):
                break
        d.wait(220)
        return d.where()

    def visitadas(self):
        for k, b in enumerate(struct.pack("<2H", 0x2001, 0x4770)):   # movs r0, #1; bx lr
            self.d.emu.memory.write_byte(CHECA_FLAG + k, b)

    def abre_voar(self):
        d = self.d
        d.touch(43, 76, 8, 200)                              # menu: POKEMON
        d.press("A", 6, 60)
        d.touch(40, 30, 8, 320)                              # Fly

    def mover(self, de, para):
        dx, dy = para[0] - de[0], para[1] - de[1]
        for tecla, n in (("DOWN" if dy > 0 else "UP", abs(dy)), ("RIGHT" if dx > 0 else "LEFT", abs(dx))):
            for _ in range(n):
                self.d.press(tecla, 4, 12)
        self.d.wait(30)


def main(rom, estado, pasta, so=None):
    os.makedirs(pasta, exist_ok=True)
    t = Teste(rom, estado, pasta)
    d = t.d
    ok_total = lugares_no_desenho(rom)
    ok, casas = rosto_em_lugar(rom)
    ok_total &= ok

    def casa(x, z):
        return casas[x // 32, z // 32]
    saida = (L.D(25, 18), casa(*L.D(25, 18)))
    abertos = []

    def abriu(addr, size):
        mem = d.emu.memory
        r3 = mem.register_arm9.r3
        abertos.append((mem.unsigned.read_short(r3), mem.unsigned.read_short(r3 + 2)))
    for a in ABRIU:
        d.emu.memory.register_exec(a, abriu)

    if so in (None, "partidas"):
        pontos = {"dawnmere": L.D(25, 18), "passway": L.gba("Passway", 18, 16), "pillarton": L.gba("Pillarton", 28, 22),
                  "route12": L.gba("Route12", 20, 15), "liga": L.gba("Liga", 18, 6),
                  "horizon_leste": (231, 297), "horizon_sul": (188, 324)}
        for nome, (x, z) in pontos.items():
            w = t.ir(x, z)
            t.foto(f"partida_{nome}_campo")
            del abertos[:]
            t.abre_voar()
            t.foto(f"partida_{nome}_mapa")
            d.press("B", 6, 200)
            t.foto(f"partida_{nome}_cancelado")
            ok = abertos[-1:] == [casa(x, z)] and w is not None and w[1:] == (x, z) and d.where() == w
            ok_total &= ok
            print(f"partida {nome:9} em {w} casa no mapa {abertos[-1:]} esperada {casa(x, z)} {'ok' if ok else 'FALHOU'}")

    if so in (None, "lugares", "voos"):
        t.ir(*saida[0])
        t.visitadas()
        t.abre_voar()
        aberto = os.path.join(pasta, "_mapa.dst")
        d.save(aberto)
        t.foto("mapa_aberto")

    if so in (None, "lugares"):
        atual = saida[1]
        fotos = []
        lugares = [(c["mapa"], c["x"], c["y"]) for c in CFG["cidades"]] + [(z["mapa"], z["x"], z["y"]) for z in CFG["areas"]]
        import mapa_voo as M
        cid = {p for c in CFG["cidades"] for p in M.casas_cidade(c)}
        for r in CFG["rotas"]:
            for cam in r["caminhos"]:
                for x, y, l, a in M.trechos(cam, cid):
                    lugares.append((r["mapa"], x + (l - 1) // 2, y + (a - 1) // 2))
        for k, (mapa, x, y) in enumerate(lugares):
            if y > 17:
                print(f"lugar {mapa} ({x},{y}): abaixo do limite do cursor")
                continue
            t.mover(atual, (x, y)); atual = (x, y)
            fotos.append((t.foto(f"lugar_{k:02d}_{mapa}"), f"{mapa} {x},{y}"))
        from PIL import Image
        cols = 6
        im = Image.new("RGB", (cols * 256, ((len(fotos) + cols - 1) // cols) * 384))
        for k, (p, _) in enumerate(fotos):
            im.paste(Image.open(p), ((k % cols) * 256, (k // cols) * 384))
        im.save(f"{pasta}/lugares.png")
        print(len(fotos), "lugares percorridos")

    if so in (None, "voos"):
        tab = V.ler(rom)
        for c in CFG["cidades"]:
            if not c["voar"]:
                continue
            nome, sp = NOMES[c["mapa"]]
            alvo = tab[sp - 1][4:7]
            d.load(aberto); d.wait(4)
            bloco = (c["x"] + (c["l"] - 1), c["y"] + (c["a"] - 1))       # a casa mais distante do canto do bloco
            t.mover(saida[1], bloco)
            t.foto(f"voo_{nome}_1cursor")
            d.press("A", 6, 60)
            t.foto(f"voo_{nome}_2pergunta")
            d.press("A", 6, 60)
            for _ in range(90):
                d.wait(15)
                w = d.where()
                if w and w == tuple(alvo):
                    break
            d.wait(200)
            w = d.where()
            t.foto(f"voo_{nome}_3chegada")
            ok = w == tuple(alvo)
            ok_total &= ok
            print(f"voo {nome:12} casa {bloco} chegada {w} esperado {tuple(alvo)} {'ok' if ok else 'FALHOU'}")

    if so in (None, "dentro"):
        for nome, mapa, x, z in (("casa", "MAP_T20R0201", 4, 5), ("centro", "MAP_T26PC0101", 6, 8)):
            w = t.ir(x, z, mapa=t.mapas[mapa])
            t.foto(f"dentro_{nome}_campo")
            del abertos[:]
            t.abre_voar()
            t.foto(f"dentro_{nome}_voar")
            ok = not abertos and d.where() == w
            ok_total &= ok
            print(f"dentro {nome} em {w}: o mapa de Voar {'nao abriu, ok' if ok else 'ABRIU - FALHOU'}")

    print("RESULTADO mapa_voo:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    a = sys.argv[1:]
    so = None
    if "--so" in a:
        k = a.index("--so"); so = a[k + 1]; del a[k:k + 2]
    sys.exit(0 if main(*a[:3], so=so) else 1)
