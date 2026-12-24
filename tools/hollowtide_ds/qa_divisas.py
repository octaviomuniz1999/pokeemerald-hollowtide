#!/usr/bin/env python3
"""Construcoes depois de cruzar cada divisa ANDANDO (23/12), na ROM de conteudo + provas/visual (warp pelo PC do quarto).

O HGSS so le a lista de construcoes quando o campo e montado; os outros testes chegam por warp e por isso nunca viram as
construcoes sumirem na divisa. Aqui, para cada divisa a pe entre headers de areas diferentes (achada pela colisao da
propria ROM) e nos dois sentidos:
 1. warp para antes da divisa, caminhada pela colisao (sem mato, sem treinador no caminho) ate um ponto do outro lado de
    onde se veem construcoes; se comecar uma luta ou uma porta for tocada, o caso falha (o campo teria sido remontado);
 2. captura; warp para a mesma posicao; captura. Cada construcao, placa e poste na tela e comparado na sua caixa
    projetada (listas_construcoes.caixa); a agua e os NPCs que se mexem saem pelo minimo entre 6 quadros de cada lado.
Mais as viagens LONGAS (varias divisas seguidas) e, com --vida, o que o jogador faz depois do cruzamento (VIDA): ir ao
meio da cidade, entrar e sair de uma porta, lutar, abrir a mochila, salvar e CONTINUE num emulador novo; no fim de cada
passo o jogador tem de andar e as construcoes tem de ser as do warp.
Uso: qa_divisas.py ROM ESTADO_DO_QUARTO PASTA [--so NOME] [--vida]     (sem --vida: so 1 e 2; com --vida: so a VIDA)
"""
import collections, os, struct, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import advance
from listas_construcoes import Mundo, lugar
import lunia_mundo as L

FERRALIA = 76
FORA = {(FERRALIA, 43), (FERRALIA, 67)}                       # vira casa de portao (check_construcoes.PORTAO)
FORA |= {(77, 93)}                                             # canto de Breezeport, pendente (check_construcoes.CANTO)
MATO, DEGRAUS = {2, 3}, range(0x30, 0x40)
DIRS = {(1, 0): "RIGHT", (-1, 0): "LEFT", (0, 1): "DOWN", (0, -1): "UP"}
# viagens longas, de cidade a cidade: (nome, inicio, fim), em tiles do GBA; comecam depois dos gatilhos de trava da historia
LONGAS = [("route2_ate_breezeport", ("Route2", 18, 20), ("Brisa", 30, 30)),
          ("breezeport_ate_route2", ("Brisa", 30, 30), ("Route2", 18, 5)),
          ("voltara_ate_tidemouth", ("Voltara", 30, 43), ("Tidemouth", 36, 24)),
          ("tidemouth_ate_voltara", ("Tidemouth", 36, 24), ("Voltara", 30, 43)),
          ("route7_ate_horizon", ("Route7", 20, 54), ("Horizon", 28, 20)),
          ("horizon_ate_route7", ("Horizon", 28, 20), ("Route7", 20, 54)),
          ("serenia_ate_pillarton", ("Serenia", 20, 21), ("Pillarton", 58, 20))]
# --vida: cruza andando ate a cidade e faz o resto do jogo ali. As portas dos centros levam aos centros do HGSS.
VIDA = [("route2_ate_breezeport", ("Route2", 18, 20), ("Brisa", 30, 30)),
        ("route4_ate_tradepost", ("Route4", 43, 17), ("Tradepost", 20, 16)),
        ("pillarton_ate_serenia", ("Pillarton", 58, 20), ("Serenia", 20, 21)),
        ("route7_ate_horizon", ("Route7", 20, 54), ("Horizon", 28, 20)),
        ("route9_ate_voltara", ("Route9", 38, 19), ("Voltara", 30, 24)),
        ("voltara_ate_tidemouth", ("Voltara", 30, 43), ("Tidemouth", 36, 24))]
BOLSA, SALVAR = (43, 115), (124, 76)                           # botoes do menu de toque (depois da Pokedex)


class Trilha:
    """Caminhos a pe pela colisao da ROM, longe do mato, dos treinadores, dos NPCs e dos tiles de warp e de gatilho."""

    def __init__(self, rom):
        import ndspy.narc, ndspy.rom
        self.m = m = Mundo(rom)
        r = ndspy.rom.NintendoDSRom.fromFile(rom)
        evs = ndspy.narc.NARC(r.getFileByName("a/0/3/2")).files
        self.terra = {t for t in m.terra() if m.perm[t] not in DEGRAUS}
        self.evita, self.portas = set(), collections.defaultdict(list)
        for h in set(m.hdr.values()):
            e = evs[struct.unpack_from("<H", m._h, m._b + 24 * h + 16)[0]]
            p = 4 + 0x14 * struct.unpack_from("<I", e, 0)[0]
            n = struct.unpack_from("<I", e, p)[0]; p += 4
            for i in range(n):
                o = struct.unpack_from("<6H8h", e, p + 0x20 * i)
                tipo, visao, x, z = o[3], o[7], o[12], o[13]
                self.evita.add((x, z))
                for d in DIRS:
                    for k in range(1, (visao + 1 if tipo in (1, 2) and 0 < visao < 12 else 1)):
                        self.evita.add((x + d[0] * k, z + d[1] * k))
            p += 0x20 * n
            n = struct.unpack_from("<I", e, p)[0]; p += 4
            for i in range(n):
                x, z, dest = struct.unpack_from("<3H", e, p + 12 * i)
                if (x // 32, z // 32) in m.hdr:
                    self.evita.add((x, z))
                    if m.header((x, z)) == h:
                        self.portas[h].append((x, z, dest))
            p += 12 * n
            n = struct.unpack_from("<I", e, p)[0]; p += 4
            for i in range(n):
                _, x, z, w, a = struct.unpack_from("<5H", e, p + 16 * i)
                self.evita |= {(x + i2, z + j2) for i2 in range(min(w, 40)) for j2 in range(min(a, 40))}

    def livre(self, t, mato=False):
        return t in self.terra and t not in self.evita and (mato or self.m.perm[t] not in MATO)

    def busca(self, de, ate=None, alcance=400, dentro=None):
        """Largura a partir de `de`: {tile: anterior}; para em `ate`; dentro(t) limita."""
        prev, q = {de: None}, collections.deque([(de, 0)])
        while q:
            u, k = q.popleft()
            if u == ate or k >= alcance:
                continue
            for d in DIRS:
                v = (u[0] + d[0], u[1] + d[1])
                if v not in prev and self.livre(v) and (dentro is None or dentro(v)):
                    prev[v] = u; q.append((v, k + 1))
        return prev

    @staticmethod
    def volta(prev, t):
        c = []
        while t is not None:
            c.append(t); t = prev[t]
        return c[::-1]

    def construcoes(self, t):
        """[(modelo, caixa na tela)] das construcoes que aparecem com o jogador no tile t."""
        out = []
        for md, x, z, (x0, x1, y1, z0, z1) in self.m.objs:
            dx, dz = x - t[0] - 0.5, z - t[1] - 0.5
            esc = 16.7 + 0.35 * dz
            a, b = 128 + (dx + x0) * esc, 128 + (dx + x1) * esc
            c, e = 98 + 13.3 * (dz + z0) - 12.5 * y1, 98 + 13.3 * (dz + z1)
            v = (max(0, int(a)), max(0, int(c)), min(256, int(b) + 1), min(192, int(e) + 1))
            if v[2] - v[0] >= 6 and v[3] - v[1] >= 10 and (v[2] - v[0]) * (v[3] - v[1]) >= 0.4 * (b - a) * (e - c):
                out.append((md, v))
        return out

    def divisas(self):
        """{(header a, header b)}: passo (tile em a, tile em b) mais perto do meio da passagem, areas diferentes."""
        P = collections.defaultdict(list)
        for t in self.terra:
            for d in DIRS:
                v = (t[0] + d[0], t[1] + d[1])
                if v in self.terra and self.m.header(t) != self.m.header(v) and self.livre(t) and self.livre(v):
                    P[(self.m.header(t), self.m.header(v))].append((t, v))
        out = {}
        for (a, b), l in P.items():
            if self.m.area(a) == self.m.area(b) or (a, b) in FORA or (b, a) in FORA:
                continue
            out[(a, b)] = sorted(l)
        return out

    def caso(self, a, b, passos):
        """(inicio em a, caminho ate o fim em b) com mais construcoes a vista no fim, e o maior trecho dentro de b."""
        melhor = None
        for t, v in passos[::max(1, len(passos) // 6)]:
            atras = self.busca(t, alcance=9, dentro=lambda u: self.m.header(u) == a)
            ini = max(atras, key=lambda u: abs(u[0] - t[0]) + abs(u[1] - t[1]))
            frente = self.busca(v, alcance=45, dentro=lambda u: self.m.header(u) == b)
            for u in frente:
                tipos = {md for md, _ in self.construcoes(u)}
                nota = (len(tipos), -(abs(u[0] - v[0]) + abs(u[1] - v[1])))
                if melhor is None or nota > melhor[0]:
                    melhor = (nota, self.volta(atras, ini)[::-1] + self.volta(frente, u))
        return melhor[1]


def quadros(d, n=6):
    out = []
    for _ in range(n):
        out.append(d.emu.screenshot().crop((0, 0, 256, 192)).convert("RGB")); d.wait(13)
    return out


def difere(A, B):
    """Mascara 256x192: pixel que nao coincide em nenhum par de quadros."""
    import numpy as np
    a = np.stack([np.asarray(x, dtype=np.int16) for x in A]); b = np.stack([np.asarray(x, dtype=np.int16) for x in B])
    m = np.full((192, 256), 999, dtype=np.int16)
    for x in a:
        for y in b:
            m = np.minimum(m, np.abs(x - y).max(axis=2))
    return m > 40


class Prova:
    def __init__(self, rom, estado, pasta):
        self.v = Visita(rom, estado, pasta)
        self.d, self.t, self.pasta, self.ok, self.rom = self.v.d, Trilha(rom), pasta, True, rom

    def anda(self, caminho):
        """Segue os tiles do caminho; devolve None ou o motivo de ter parado."""
        d = self.d
        for alvo in caminho[1:]:
            for tenta in range(12):
                w = d.where()
                if w and (w[1], w[2]) == alvo:
                    break
                if not d.top_is_field():
                    d.wait(60)
                    if not d.top_is_field():
                        return f"saiu do campo antes de {alvo}"
                passo = (alvo[0] - w[1], alvo[1] - w[2])
                if passo not in DIRS:
                    return f"fora do caminho em {w}, indo a {alvo}"
                if tenta and d.box_visible():
                    advance(d, 3)
                d.press(DIRS[passo], 16, 8)
            else:
                return f"parado em {d.where()} antes de {alvo}"
        return None

    def compara(self, nome, onde, andando, warp):
        """Construcoes na tela: a pe x por warp."""
        from PIL import Image
        m = difere(andando, warp)
        ruins, vistas = [], self.t.construcoes(onde)
        for md, (x0, y0, x1, y1) in vistas:
            f = m[y0:y1, x0:x1].mean()
            if f > 0.15:
                ruins.append(f"{md:#x} em {x0},{y0} ({f:.0%})")
        im = Image.new("RGB", (512, 192)); im.paste(andando[-1], (0, 0)); im.paste(warp[-1], (256, 0))
        im.save(f"{self.pasta}/{nome}.png")
        return ruins, len(vistas), m.mean()

    def linha(self, nome, ok, txt):
        self.ok &= bool(ok)
        print(f"{nome:34} {txt} {'ok' if ok else 'FALHOU'}", flush=True)

    def warp_em(self, t):
        r = self.v.ir(*t, espera=60); advance(self.d, 3); self.d.wait(60)
        return r

    def cruza(self, nome, caminho):
        """Passos 1 e 2 de um caso; deixa o jogador no fim, a pe, e devolve se deu certo."""
        d, fim = self.d, caminho[-1]
        self.warp_em(caminho[0])
        erro = self.anda(caminho)
        d.wait(120)
        a = quadros(d); w = d.where()
        if erro or not w or (w[1], w[2]) != fim:
            self.v.foto(f"{self.pasta}/{nome}_parou.png")
            self.linha(nome, False, f"{caminho[0]} -> {fim}: {erro or w}")
            return False
        self.warp_em(fim)
        b = quadros(d)
        ruins, n, geral = self.compara(nome, fim, a, b)
        self.linha(nome, not ruins and n > 0, f"{caminho[0]} -> {fim} ({len(caminho) - 1} passos), {n} construcoes na tela, "
                                              f"tela {geral:.1%} diferente" + (f"; diferentes: {', '.join(ruins)}" if ruins else ""))
        return not ruins


    # --- depois do cruzamento -----------------------------------------------------------------------------------------
    def igual_ao_warp(self, nome, passos=3):
        """O jogador anda e a tela, no lugar em que ele parou, e a do warp."""
        d = self.d
        d.wait(90)
        if not d.top_is_field():
            self.v.foto(f"{self.pasta}/{nome}.png"); self.linha(nome, False, "nao voltou ao campo"); return
        antes = d.where()
        andou = False
        for k in ("DOWN", "LEFT", "UP", "RIGHT") * 2:
            d.press(k, 16, 24); w = d.where()
            passos -= w != antes
            andou |= w != antes; antes = w
            if passos <= 0:
                break
        d.wait(90)
        a, w = quadros(d), d.where()
        salvo = f"{self.pasta}/_vida.dst"; d.save(salvo)
        self.warp_em((w[1], w[2]))
        b = quadros(d)
        ruins, n, geral = self.compara(nome, (w[1], w[2]), a, b)
        d.load(salvo); d.wait(4)
        self.linha(nome, andou and not ruins, f"{w}, anda {andou}, {n} construcoes, tela {geral:.1%} diferente"
                   + (f"; diferentes: {', '.join(ruins)}" if ruins else ""))

    def ate(self, destino_ok, mato=False):
        """Anda ate o tile mais perto que satisfaz destino_ok; devolve o tile ou None."""
        w = self.d.where(); de = (w[1], w[2])
        if mato:                                               # deixa pisar no mato so no ultimo tile
            prev = self.t.busca(de)
            alvos = [(u, (u[0] + a, u[1] + b)) for u in prev for a, b in DIRS
                     if destino_ok((u[0] + a, u[1] + b)) and self.t.livre((u[0] + a, u[1] + b), mato=True)]
            if not alvos:
                return None
            cams = [(self.t.volta(prev, u), v) for u, v in alvos[:1]]
            c = cams[0][0] + [cams[0][1]]
        else:
            prev = self.t.busca(de)
            u = next((u for u in prev if destino_ok(u)), None)
            if u is None:
                return None
            c = self.t.volta(prev, u)
        erro = self.anda(c) if len(c) > 1 else None
        if erro:
            print("   ", erro)
        return c[-1]

    def vida(self, nome, caminho):
        d = self.d
        if not self.cruza(nome, caminho):
            return
        self.warp_em(caminho[0]); self.anda(caminho); d.wait(60)   # de novo a pe: o cruza() terminou num warp
        inicio = f"{self.pasta}/_{nome}.dst"; d.save(inicio)
        h = d.where()[0]
        portas = {(x, z + 1): dest for x, z, dest in self.t.portas[h] if (x, z) not in self.t.terra and dest < 540}
        u = self.ate(lambda t: t in portas)                        # porta mais perto, a pe
        if u:
            d.press("UP", 24, 200); advance(d, 2); d.wait(60)
            dentro = d.where(); self.v.foto(f"{self.pasta}/{nome}_dentro.png")
            for _ in range(3):
                d.press("DOWN", 20, 60)
                if d.where()[0] == h:
                    break
            d.wait(240); advance(d, 2)
            if not dentro or dentro[0] == h or d.where()[0] != h:
                self.linha(f"{nome}_porta", False, f"porta {u}: dentro {dentro}, fora {d.where()}")
            else:
                self.igual_ao_warp(f"{nome}_porta")
        else:
            self.linha(f"{nome}_porta", False, "sem porta alcancavel")
        d.load(inicio); d.wait(4)
        d.touch(*BOLSA, 8, 200)
        abriu = not d.top_is_field(); self.v.foto(f"{self.pasta}/{nome}_mochila_aberta.png")
        self.fecha_menu()
        if not abriu:
            self.linha(f"{nome}_mochila", False, "a mochila nao abriu")
        else:
            self.igual_ao_warp(f"{nome}_mochila")
        depois = self.v.pc                                     # luta com o time da prova (o do laboratorio nao foge do Nv. 47)
        self.v.pc = self.pc_prova
        self.warp_em(caminho[0]); self.anda(caminho); d.wait(60)
        self.luta(nome)
        self.v.pc = depois
        d.load(inicio); d.wait(4)
        self.salva(nome)

    def fecha_menu(self):
        """B ate o menu de toque sair do modo de escolha (o botao rosa CHECK volta)."""
        for _ in range(14):
            self.d.press("B", 6, 100)
            r, g, b = self.d.emu.screenshot().getpixel((172, 350))[:3]
            if self.d.top_is_field() and r > 180 and g < 140:
                break

    def luta(self, nome):
        d = self.d
        u = self.ate(lambda t: self.t.m.perm.get(t) in MATO, mato=True)
        if not u:
            print(f"{nome}_luta: sem mato ao alcance"); return
        w0, houve = d.where(), False
        for k in range(400):
            viz = next(((x, z) for x, z in ((u[0] + 1, u[1]), (u[0] - 1, u[1]), (u[0], u[1] + 1), (u[0], u[1] - 1))
                        if self.t.livre((x, z), mato=True)), None)
            w = d.where()
            alvo = viz if (w[1], w[2]) == u else u
            passo = (alvo[0] - w[1], alvo[1] - w[2])
            d.press(DIRS.get(passo, "DOWN"), 16, 12)
            if not d.top_is_field():
                houve = True; break
        self.v.foto(f"{self.pasta}/{nome}_luta_tela.png")
        from qa_loja import menu_batalha
        for _ in range(400):                                   # foge (o time do laboratorio e fraco para as rotas de longe)
            if menu_batalha(d):
                d.touch(128, 178, 6, 90)
            else:
                d.press("B", 4, 26)
            if d.top_is_field():
                d.wait(60)
                if d.top_is_field():
                    break
        advance(d, 4)
        if not houve:
            self.linha(f"{nome}_luta", False, f"nenhuma luta em {w0}"); return
        self.igual_ao_warp(f"{nome}_luta", passos=1)

    def salva(self, nome):
        """SAVE pelo menu e CONTINUE num processo novo, sem savestate."""
        from qa_save import DSV_DIR
        d = self.d
        os.makedirs(DSV_DIR, exist_ok=True)
        w = d.where()
        d.touch(*SALVAR, 8, 120)
        for _ in range(6):
            d.press("A", 4, 150)
        d.wait(750); self.fecha_menu()
        self.igual_ao_warp(f"{nome}_salvou")
        rom = self.rom
        dsv = os.path.join(DSV_DIR, os.path.splitext(os.path.basename(rom))[0] + ".dsv")
        r = subprocess.run([sys.executable, __file__, "--continue", rom, self.v.pc, self.pasta, nome, *map(str, w)],
                           capture_output=True, text=True, env={**os.environ, "QA_DSV": dsv})
        l = [x for x in r.stdout.splitlines() if x.startswith(nome)]
        print("\n".join(l) if l else r.stdout[-300:] + r.stderr[-600:], flush=True)
        self.ok &= bool(l) and all(x.endswith(" ok") for x in l)


def continua(rom, pc, pasta, nome, *w):
    """Processo novo: liga, CONTINUE; o jogador tem de estar onde salvou, andar, e ver as construcoes do warp."""
    from ds_driver import DS
    w = tuple(map(int, w))
    p = Prova.__new__(Prova)
    p.d = d = DS(rom); p.t, p.pasta, p.ok, p.rom = Trilha(rom), pasta, True, rom
    p.v = v = Visita.__new__(Visita); v.d = d; v.pc = pc
    from qa_visual import headers
    v.hdr = headers(rom)
    for i in range(200):
        d.wait(60); d.press("START" if i % 2 else "A", 4, 30)
        if i > 10 and d.top_is_field():
            break
    d.wait(200); advance(d, 3)
    d.press("DOWN", 16, 30); d.press("UP", 16, 30)            # o gancho do avatar so dispara quando o jogador anda
    g = d.where()
    p.linha(f"{nome}_continue_lugar", g and g[0] == w[0] and abs(g[1] - w[1]) + abs(g[2] - w[2]) <= 2, f"salvou em {w}, CONTINUE em {g}")
    p.igual_ao_warp(f"{nome}_continue")


def pos_laboratorio(p, estado):
    """Jogo depois do laboratorio (Pokedex, mochila, SAVE no menu), andando; o PC do quarto continua sendo o do warp."""
    from qa_loja import ao_lab_e_volta
    d = p.d
    d.load(estado); d.wait(30)
    w = ao_lab_e_volta(d, p.rom, p.pasta)
    d.press("UP", 16, 24); d.press("UP", 4, 20)
    p.pc_prova = p.v.pc
    p.v.pc = os.path.join(p.pasta, "_pc_depois_do_lab.dst"); d.save(p.v.pc)
    p.linha("laboratorio", w == (64, 6, 6), f"de volta ao PC em {w}")


def main(argv):
    if argv[0] == "--continue":
        continua(*argv[1:]); return True
    rom, estado, pasta = argv[:3]
    so = argv[argv.index("--so") + 1] if "--so" in argv else ""
    os.makedirs(pasta, exist_ok=True)
    p = Prova(rom, estado, pasta)
    vida = "--vida" in argv
    if vida:
        pos_laboratorio(p, estado)
    for (a, b), passos in [] if vida else sorted(p.t.divisas().items(), key=lambda x: (min(x[0]), max(x[0]), x[0])):
        cam = p.t.caso(a, b, passos)
        nome = f"{lugar(cam[0])}_{lugar(cam[-1])}_{a}_{b}".replace("/", "_")
        if so in nome:
            p.cruza(nome, cam)
    for nome, i, f in VIDA if vida else LONGAS:
        if so not in nome:
            continue
        i, f = L.gba(*i), L.gba(*f)
        prev = p.t.busca(i, f)
        perto = [u for u in prev if abs(u[0] - f[0]) + abs(u[1] - f[1]) <= 14 and p.t.m.header(u) == p.t.m.header(f)]
        if not perto:
            p.linha(nome, False, f"sem caminho de {i} a {f}"); continue
        f = max(perto, key=lambda u: len({md for md, _ in p.t.construcoes(u)}))   # onde se veem mais construcoes
        (p.vida if vida else p.cruza)(nome, p.t.volta(prev, f))
    print("RESULTADO divisas_vida:" if vida else "RESULTADO divisas:", "ok" if p.ok else "FALHOU")
    return p.ok


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(sys.argv[1:]) else 1)
