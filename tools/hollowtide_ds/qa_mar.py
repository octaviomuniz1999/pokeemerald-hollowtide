#!/usr/bin/env python3
"""Mar com Surf entre Breezeport, Passway e Tidemouth/Route 11 (24/12): o escurecimento curto que troca o mapa montado
(mar.py). ROM de conteudo + provas/visual; o PC da prova da Surf ao Tyranitar e a insignia (so na prova: na historia o Surf vem
depois da Nami). O jogador entra na agua pela margem, com A e "Want to use Surf?", e surfa pela colisao da propria ROM.
Um gancho na montagem do campo (retorno de MapHeader_GetAreaDataBank, overlay 1) anota cada area montada e onde; outro conta as
trocas de musica. Nas travessias o contador do Repel fica cheio, para uma luta nao remontar o campo no lugar do escurecimento.
1. TRAVESSIAS: Breezeport <-> Tidemouth, nos dois sentidos, ao largo (um escurecimento) e passando perto de Passway (dois).
   A cada linha: um unico escurecimento, no meio do mar; mesmo tile, mesma direcao, ainda surfando, sem trocar a musica; ida
   e volta em cima da linha nao escurecem de novo; desembarque a pe; construcoes iguais as de um warp; entrar e sair da porta
   mais perto. Passway por perto: as construcoes sao comparadas da agua. E a prainha da Passway (28/12) para as duas cidades, ida e volta.
   CASA DE PORTAO da Passway, vindo de Tidemouth em linha reta: escurece em z 188, antes de ela entrar na tela, e ela aparece.
   SO NA PRAINHA: da vila so se alcanca o mar nos tiles PRAINHA (pela colisao da ROM); em (244,204), virado para cima, o A nao oferece
   o Surf; na prainha oferece. A PE: da areia a frente do Center pela escada e de volta, com o seguidor atras.
2. MAR: mochila e luta (fugindo) dos dois lados da linha, e mochila em cada celula de mar com o header de outra regiao: a area
   montada e a do lugar, segue surfando.
3. VOAR: do mar, antes e depois da linha, para Dawnmere: chega a pe, com as construcoes certas.
4. --saves (sem faketime): SAVE e CONTINUE num processo novo, antes, em cima e depois da linha; dali termina a travessia. Na prainha: na
   areia, na agua ao lado e em cima da linha.
Uso: qa_mar.py ROM ESTADO_DO_QUARTO PASTA [--so NOME] [--saves]
"""
import collections, os, struct, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import advance
from qa_encontros import SURF
from qa_liga2 import Sessao, ram
from qa_divisas import Prova, DIRS, quadros, BOLSA, Trilha
from qa_mapa_voo import escolhe
from listas_construcoes import AGUA
import mar
import lunia_mundo as L

MONTOU, PLAYBGM, REPEL, SPAWN = 0x021E63D6, 0x02005D48, 0x0202DB04, 0x0203BA5C
COD = SURF + struct.pack("<4H", 295, 3, 295, 4) + struct.pack("<12H", 30, 106, 30, 283, 30, 285, 30, 286, 30, 2491, 30, 2497)
VOAR = struct.pack("<4H", 139, 0x8004, 0, 19)                    # set_mon_move ultimo, 0, MOVE_FLY (1o botao do submenu)
SALVAR = (124, 115)                                              # botao SAVE no menu da prova (sem a Pokedex, um lugar abaixo)
NOMES = {v: k for k, v in DIRS.items()}
OPOSTO = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
FACE = {"UP": 0, "DOWN": 1, "LEFT": 2, "RIGHT": 3}
REGIAO = {a: r for r, ars in mar.REGIOES.items() for a in ars}
# margens: (tile de terra, lado da agua)
COSTAS = {"breezeport": ((168, 210), "RIGHT"), "tidemouth": ((257, 177), "DOWN"), "passway": ((217, 213), "LEFT")}
PASSWAY_AGUA, PASSWAY_TERRA = (244, 199), (244, 204)           # a agua em frente ao morro; o antigo embarque
PRAINHA, VILA = {(217, 213), (216, 214), (215, 215), (214, 216)}, (239, 222)   # onde se embarca na Passway (gba2grade.PRAINHA); a praca da vila
PES = [(219, 213), (219, 206), (224, 206), (224, 214)]              # da areia, pela escada, ate a rua do Center
TRAVESSIAS = [(a, b, por) for a, b in (("breezeport", "tidemouth"), ("tidemouth", "breezeport")) for por in (None, "passway")]
TRAVESSIAS += [("passway", "breezeport", None), ("breezeport", "passway", None), ("passway", "tidemouth", None), ("tidemouth", "passway", None)]
AO_LARGO = [(195, 200), (215, 187)]                 # Breezeport-Tidemouth ao norte das zonas de Passway: um escurecimento so
COSTAS |= {"route10": ((239, 106), "LEFT"), "brisa_sul": ((146, 224), "DOWN")}
AGUAS_VIZINHAS = [("tidemouth", [(150, 175)]), ("route10", [(210, 120), (150, 150), (150, 165)]), ("brisa_sul", [(165, 260), (200, 240)])]


class Mar(Prova):
    def __init__(self, rom, estado, pasta):
        super().__init__(rom, estado, pasta)
        self.prepara()

    def prepara(self):
        self.s = Sessao(self.v, self.pasta)
        m = self.t.m
        self.agua = {t for t, b in m.perm.items() if b in AGUA}
        # a zona 2 do mar cobre tambem a prainha e o caminho ate o Center: em terra o gatilho dela nunca dispara (a regiao ja e a 2)
        self.t.evita -= {(x, z) for x in range(214, 225) for z in range(206, 216)}
        self.montou, self.musica, self.repel = [], [], True
        self.t.construcoes = self.construcoes
        mem = self.d.emu.memory
        self.mem = mem

        def on_area(a, n):
            r = mem.register_arm9.r0
            if r < 30:
                self.montou.append((r, self.d.where()))
        mem.register_exec(MONTOU, on_area)
        mem.register_exec(PLAYBGM, lambda a, n: self.musica.append(mem.register_arm9.r0))
        mem.register_exec(REPEL + 2, lambda a, n: mem.write_byte(mem.register_arm9.r0, 200 if self.repel else 0))

    def altura(self, t):
        """Altura do chao no tile (BDHC da ROM)."""
        import bdhc, ndspy.narc, ndspy.rom
        from land_data import Land
        m = self.t.m
        if not hasattr(m, "bdhc"):
            m.lands = ndspy.narc.NARC(ndspy.rom.NintendoDSRom.fromFile(self.rom).getFileByName("a/0/6/5")).files; m.bdhc = {}
        k = m.m.land[t[1] // 32 * m.m.w + t[0] // 32]
        if k not in m.bdhc:
            b = bytes(Land(m.lands[k]).rest); m.bdhc[k] = bdhc.Bdhc(b[b.find(b"BDHC"):])
        return m.bdhc[k].height(t[0] % 32 + 0.5, t[1] % 32 + 0.5)

    def construcoes(self, t):
        """Trilha.construcoes contando a altura: do mar, a costa alta aparece mais acima na tela."""
        h, out = self.altura(t), []
        for (md, x, z, (x0, x1, y1, z0, z1)), y in zip(self.t.m.objs, self.t.m.alturas):
            dx, dz, sobe = x - t[0] - 0.5, z - t[1] - 0.5, 12.5 * (y - h)
            if abs(dx) > 20 or abs(dz) > 20:
                continue
            esc = 16.7 + 0.35 * dz
            a, b = 128 + (dx + x0) * esc, 128 + (dx + x1) * esc
            c, e = 98 + 13.3 * (dz + z0) - 12.5 * y1 - sobe, 98 + 13.3 * (dz + z1) - sobe
            v = (max(0, int(a)), max(0, int(c)), min(256, int(b) + 1), min(192, int(e) + 1))
            if v[2] - v[0] >= 6 and v[3] - v[1] >= 10 and (v[2] - v[0]) * (v[3] - v[1]) >= 0.4 * (b - a) * (e - c):
                out.append((md, v))
        return out

    def estado(self):
        """(tile, direcao, surfando)"""
        d = self.d
        w = d.where()
        o = d.u32(d.avatar + 0x30)
        return (w[1], w[2]), d.u32(o + 0x28), d.u32(d.avatar + 0x18) == 2

    def embarca(self, costa, cod=b""):
        (x, z), lado = COSTAS[costa]
        self.s.ir(self.v.hdr(x, z), x, z, cod=COD + cod, lado=FACE[lado])
        d = self.d
        d.press("A", 4, 60)
        for _ in range(12):
            d.wait(40)
            if d.box_visible():
                d.press("A", 4, 40)
            if self.estado()[2]:
                break
        d.wait(240)
        return self.estado()[2]

    def dist(self, ate):
        q, D = collections.deque([ate]), {ate: 0}
        while q:
            u = q.popleft()
            for dx, dz in DIRS:
                v = (u[0] + dx, u[1] + dz)
                if v in self.agua and v not in D:
                    D[v] = D[u] + 1; q.append(v)
        return D

    def surfa(self, ate, para=None):
        """Surfa ate o tile (ou ate para() ser verdade)."""
        d, D, ultimo = self.d, self.dist(ate), None
        parado = 0
        if ate not in D or self.estado()[0] not in D:
            print("    sem caminho de agua de", self.estado()[0], "a", ate); return False
        for _ in range(900):
            t, _, surf = self.estado()
            if t == ate or (para and para()):
                return True
            if not surf or parado > 40:
                print("    parou de surfar em", t, "surf", surf); return False
            op = sorted((D.get((t[0] + dx, t[1] + dz), 9999), k != ultimo, k) for (dx, dz), k in DIRS.items())
            ultimo = op[0][2] if op[0][0] < 9999 else ultimo
            d.press(ultimo, 6, 6)
            for _ in range(20):                                  # tela escurecendo: espera o jogo devolver o controle
                if d.top_is_field():
                    break
                d.wait(15)
            parado = parado + 1 if self.estado()[0] == t else 0
        print("    nao chegou a", ate, "em 900 passos:", self.estado())
        return False

    def regiao_montada(self):
        return REGIAO.get(self.montou[-1][0]) if self.montou else None

    def area_certa(self, n=1):
        """As ultimas n montagens usaram a area do tile em que o jogador estava."""
        t = self.estado()[0]
        return len(self.montou) >= n and self.montou[-1][0] == self.t.m.area_em(t)

    def desembarca(self, costa):
        (x, z), lado = COSTAS[costa]
        dx, dz = NOMES[lado]
        ok = self.surfa((x + dx, z + dz))
        self.d.press(OPOSTO[lado], 16, 90)
        t, _, surf = self.estado()
        self.d.wait(60)
        return ok and not surf and t in self.t.terra

    def agua_da_costa(self, costa):
        if costa == "passway":
            return PASSWAY_AGUA
        (x, z), lado = COSTAS[costa]
        return x + NOMES[lado][0], z + NOMES[lado][1]

    def linha_do_mar(self, de, ate, nome=None):
        """Surfa de `de` para `ate` e para logo depois do escurecimento; confere o que tem de ficar igual."""
        d = self.d
        nome = nome or f"{de}_{ate}"
        n, m = len(self.montou), len(self.musica)
        for ponto in {("breezeport", "tidemouth"): AO_LARGO, ("tidemouth", "breezeport"): AO_LARGO[::-1]}.get((de, ate), []):
            self.surfa(ponto)
        chegou = self.surfa(self.agua_da_costa(ate), para=lambda: len(self.montou) > n or not d.top_is_field())
        q = 0
        d.wait(20)
        t, f, surf = self.estado()
        while q < 600 and not (d.top_is_field() and len(self.montou) > n and q > 60):
            d.wait(4); q += 4
        d.wait(30)
        t2, f2, surf2 = self.estado()
        troca = self.montou[n:]
        ok = chegou and len(troca) == 1 and t == t2 and f == f2 and surf and surf2 and self.area_certa() and self.musica[m:] == []
        self.v.foto(f"{self.pasta}/{nome}_1_linha.png")
        self.linha(f"{nome}_linha", ok, f"em {t2}, montou {troca}, direcao {f}->{f2}, surf {surf}->{surf2}, musica {self.musica[m:]}")
        return ok, t2

    def cruza_linha(self, de, ate, nome):
        """linha_do_mar e, em cima dela, vai e volta: 4 tiles para tras e de novo, tres vezes, sem escurecer."""
        antes = self.estado()[0]
        ok, t = self.linha_do_mar(de, ate, nome)
        if not ok:
            return False
        n = len(self.montou)
        D = self.dist(antes)
        tras = t
        for _ in range(4):
            tras = min(((tras[0] + a, tras[1] + b) for a, b in DIRS if (tras[0] + a, tras[1] + b) in D), key=D.get)
        foi = all([self.surfa(u) for u in (tras, t) * 3])
        self.linha(f"{nome}_vai_e_volta", foi and len(self.montou) == n, f"entre {tras} e {t}, montou de novo {self.montou[n:]}")
        return True

    def frente_de_passway(self, nome):
        """Passway vista da agua, igual a de um warp: o morro, da costa norte (nao ha construcao a vista dali: conta a tela
        toda), e as construcoes, do tile da zona de Passway (mar.ZONAS) de onde se veem mais. Segue dali, surfando."""
        d = self.d
        zona = [t for t in self.dist(PASSWAY_AGUA) if any(r == 2 and x0 <= t[0] <= x1 and z0 <= t[1] <= z1
                                                          for _, _, r, x0, z0, x1, z1 in mar.ZONAS)]
        melhor = max(zona, key=lambda t: (len(self.t.construcoes(t)), -abs(t[0] - PASSWAY_AGUA[0]) - abs(t[1] - PASSWAY_AGUA[1])))
        for lugar, w in (("morro", PASSWAY_AGUA), ("construcoes", melhor)):
            n = len(self.montou)
            ok = self.surfa(w) and len(self.montou) == n; d.wait(120); a = quadros(d)
            depois = f"{self.pasta}/_{nome}.dst"; d.save(depois)
            self.v.foto(f"{self.pasta}/{nome}_2_{lugar}.png")
            self.warp_em(w); b = quadros(d)
            ruins, k, geral = self.compara(f"{nome}_3_{lugar}", w, a, b)
            d.load(depois); d.wait(4)
            self.linha(f"{nome}_{lugar}", ok and not ruins and geral < 0.05 and (k > 0 or lugar == "morro"),
                       f"da agua em {w}: {k} construcoes, tela {geral:.1%} diferente {ruins}")

    def travessia(self, de, ate, por=None):
        d = self.d
        nome = f"{de}_{ate}" + (f"_por_{por}" if por else "")
        embarcou = self.embarca(de)
        self.v.foto(f"{self.pasta}/{nome}_0_embarque.png")
        if not embarcou:
            self.linha(nome, False, "nao embarcou"); return
        if por:
            if not self.cruza_linha(de, por, f"{nome}_1a"):
                return
            self.frente_de_passway(nome)
            if not self.cruza_linha(por, ate, f"{nome}_2a"):
                return
        elif not self.cruza_linha(de, ate, nome):
            return
        n = len(self.montou)
        ok = self.desembarca(ate)
        w = self.estado()[0]
        self.linha(f"{nome}_desembarque", ok and len(self.montou) == n, f"a pe em {w}, montou de novo {self.montou[n:]}")
        self.v.foto(f"{self.pasta}/{nome}_2_costa.png")
        if not ok:
            return
        d.wait(120); a = quadros(d)
        depois = f"{self.pasta}/_{nome}.dst"; d.save(depois)
        self.warp_em(w); b = quadros(d)
        ruins, k, geral = self.compara(f"{nome}_3_compara", w, a, b)
        self.linha(f"{nome}_costa", not ruins and (k > 0 or ate == "passway" and geral < 0.05), f"{k} construcoes, tela {geral:.1%} diferente {ruins}")
        d.load(depois); d.wait(4)
        self.porta(nome)

    def casa_de_portao(self):
        """De Tidemouth em linha reta para a casa de portao da Passway: escurece antes de ela aparecer, e ela esta la (25/12)."""
        d = self.d
        if not (self.embarca("tidemouth") and self.surfa((240, 183))):
            self.linha("casa_de_portao", False, "nao chegou"); return
        n = len(self.montou)
        ok = self.surfa((240, 187)) and len(self.montou) == n
        ok = ok and self.surfa((240, 193)); d.wait(120); novas = self.montou[n:]
        a = quadros(d); self.v.foto(f"{self.pasta}/casa_de_portao.png")
        self.warp_em((240, 193)); b = quadros(d)
        ruins, k, geral = self.compara("casa_de_portao_compara", (240, 193), a, b)
        self.linha("casa_de_portao", ok and len(novas) == 1 and novas[0][1][2] == 188 and not ruins and k > 0,
                   f"montou {novas}, em (240, 193): {k} construcoes, tela {geral:.1%} diferente {ruins}")

    def oferece(self, x, z, lado):
        """Warp para (x, z) com o Surf e a insignia, vira para o lado e A: (tile, direcao, a caixa abriu, surfando)."""
        d = self.d
        self.s.ir(self.v.hdr(x, z), x, z, cod=COD, lado=FACE[lado])
        t, f, _ = self.estado()
        d.press("A", 4, 60)
        caixa = False
        for _ in range(12):
            d.wait(20); caixa |= d.box_visible()
        return t, f, caixa, self.estado()[2]

    def sem_surf(self):
        (x, z), lado = COSTAS["breezeport"]
        c = self.oferece(x, z, lado)
        self.linha("com_surf_breezeport", c == ((x, z), FACE[lado], True, False), f"{c}: a caixa do Surf abre na margem")
        e = self.oferece(*PASSWAY_TERRA, "UP")
        self.v.foto(f"{self.pasta}/sem_surf_passway.png")
        self.linha("sem_surf_passway", e == (PASSWAY_TERRA, FACE["UP"], False, False), f"{e}: sem caixa e a pe")
        fila, terra, mar_ = [VILA], {VILA}, set(self.dist(PASSWAY_AGUA))
        for u in fila:
            for dx, dz in DIRS:
                v = (u[0] + dx, u[1] + dz)
                if v in self.t.terra and v not in terra and 192 <= v[0] < 288 and 192 <= v[1] < 234:
                    terra.add(v); fila.append(v)
        beira = {u for u in terra if any((u[0] + dx, u[1] + dz) in mar_ for dx, dz in DIRS)}
        self.linha("so_na_prainha", beira == PRAINHA, f"{len(terra)} tiles a pe; encostam no mar: {sorted(beira)}")
        (x, z), lado = COSTAS["passway"]
        c = self.oferece(x, z, lado)
        self.linha("com_surf_prainha", c == ((x, z), FACE[lado], True, False), f"{c}: a caixa do Surf abre na areia")

    def vai(self, pontos):
        d = self.d
        for x, z in pontos:
            for _ in range(60):
                t = self.estado()[0]
                if t == (x, z):
                    break
                k = "LEFT" if t[0] > x else "RIGHT" if t[0] < x else "UP" if t[1] > z else "DOWN"
                d.press(k, 8, 24)
            else:
                return False
        return True

    def a_pe(self):
        """Desembarca na prainha, sobe a escada ate a rua do Center, desce, embarca de novo e volta a areia; fotos com o seguidor."""
        if not (self.embarca("passway") and self.surfa((210, 212))):
            self.linha("prainha_a_pe", False, "nao embarcou"); return
        n = len(self.montou)
        ok = self.desembarca("passway"); self.d.wait(120); self.v.foto(f"{self.pasta}/prainha_desembarcou.png")
        sobe = self.vai(PES); self.d.wait(60); self.v.foto(f"{self.pasta}/prainha_em_cima.png")
        desce = self.vai(PES[::-1] + [COSTAS["passway"][0]]); self.d.wait(60); self.v.foto(f"{self.pasta}/prainha_em_baixo.png")
        self.linha("prainha_a_pe", ok and sobe and desce and len(self.montou) == n, f"desembarca {ok}, sobe {sobe}, desce {desce}, em {self.estado()}")

    def porta(self, nome):
        """A porta mais perto, a pe, desde a praia; dentro e de volta."""
        d = self.d
        h = d.where()[0]
        portas = {(x, z + 1): dest for x, z, dest in self.t.portas[h] if (x, z) in self.t.m.portas}
        u = self.ate(lambda t: t in portas)
        if not u:
            self.linha(f"{nome}_porta", False, f"sem porta alcancavel a partir de {d.where()}"); return
        d.wait(60); a, w = quadros(d), d.where()
        d.press("UP", 24, 200); advance(d, 2); d.wait(60)
        dentro = d.where()
        self.v.foto(f"{self.pasta}/{nome}_4_dentro.png")
        for _ in range(3):
            d.press("DOWN", 20, 60)
            if d.where()[0] == h:
                break
        d.wait(240); advance(d, 2)
        fora = d.where()
        ok = w and dentro and fora and dentro[0] != h and fora[0] == h
        self.warp_em((w[1], w[2])); b = quadros(d)
        for im in b:                                             # o jogador saindo da porta e o seguidor ao lado nao contam (depois do warp nao ha seguidor)
            im.paste(a[-1].crop((96, 68, 160, 112)), (96, 68))
        for im in a[:-1]:
            im.paste(a[-1].crop((96, 68, 160, 112)), (96, 68))
        ruins, k, geral = self.compara(f"{nome}_5_porta", (w[1], w[2]), a, b)
        self.linha(f"{nome}_porta", ok and not ruins and k > 0, f"porta {u}: dentro {dentro}, fora {fora}; {k} construcoes {ruins}")

    # --- mochila, luta e Voar -----------------------------------------------------------------------------------------
    def mochila(self, nome):
        d = self.d
        antes, n = self.estado(), len(self.montou)
        d.touch(*BOLSA, 8, 200)
        abriu = not d.top_is_field(); self.fecha_menu(); d.wait(60)
        e = self.estado()
        self.linha(f"{nome}_mochila", abriu and e == antes and len(self.montou) == n + 1 and self.area_certa(),
                   f"abriu {abriu}, {antes} -> {e}, montou {self.montou[n:]}, area do lugar {self.t.m.area_em(e[0])}")

    def luta_no_mar(self, nome):
        from qa_loja import menu_batalha
        d = self.d
        self.repel, n = False, len(self.montou)
        t = self.estado()[0]
        lado = next(k for (dx, dz), k in DIRS.items() if all((t[0] + dx * i, t[1] + dz * i) in self.agua for i in (1, 2, 3)))
        houve = False
        for k in range(1500):                                    # 4% de selvagens na agua: pode demorar
            d.press(lado if k % 6 < 3 else OPOSTO[lado], 6, 6)
            if not d.top_is_field():
                d.wait(60)
                if not d.top_is_field():
                    houve = len(self.montou) == n; break
        for _ in range(400):
            if menu_batalha(d):
                d.touch(128, 178, 6, 90)
            else:
                d.press("B", 4, 26)
            if d.top_is_field():
                d.wait(60)
                if d.top_is_field():
                    break
        self.repel = True
        advance(d, 3); d.wait(60)
        e = self.estado()
        self.linha(f"{nome}_luta", houve and len(self.montou) == n + 1 and e[2] and self.area_certa(),
                   f"luta {houve}, em {e}, montou {self.montou[n:]}, area do lugar {self.t.m.area_em(e[0])}")
        self.v.foto(f"{self.pasta}/{nome}_luta_depois.png")

    def voa(self, nome):
        d, mem = self.d, self.mem
        x, z = L.gba("Dawnmere", 2, 10)
        n = len(self.montou)
        d.touch(43, 76, 8, 200); d.press("A", 6, 60)
        self.v.foto(f"{self.pasta}/{nome}_voar_menu.png")
        d.touch(40, 30, 8, 300)
        d.emu.screenshot().save(f"{self.pasta}/{nome}_voar_mapa.png")
        escolhe(d, "MAP_T20", *self.estado()[0]); d.press("A", 6, 30)
        for _ in range(100):
            d.wait(15); w = d.where()
            if w and w[1:] == (x, z):
                break
        d.wait(300)
        e = self.estado()
        a = quadros(d); self.warp_em((x, z)); b = quadros(d)
        ruins, k, _ = self.compara(f"{nome}_voar", (x, z), a, b)
        self.linha(f"{nome}_voar", e[0] == (x, z) and not e[2] and not ruins and k > 0,
                   f"chegou em {e} (esperado {(x, z)} a pe), {k} construcoes {ruins}")

    def no_mar(self):
        """Mochila e luta antes e depois da linha Breezeport-Passway e na baia da Route 11; Voar dos dois lados."""
        if not (self.embarca("breezeport", VOAR) and self.surfa((185, 210))):
            self.linha("no_mar", False, "nao chegou ao meio do mar"); return
        antes = f"{self.pasta}/_antes.dst"; self.d.save(antes)
        self.mochila("antes"); self.luta_no_mar("antes")
        self.d.load(antes); self.d.wait(4); self.voa("antes")
        self.d.load(antes); self.d.wait(4)
        self.linha_do_mar("breezeport", "passway")
        depois = f"{self.pasta}/_depois.dst"; self.d.save(depois)
        self.mochila("depois")                                   # sem luta: a agua de Passway nao tem selvagens (nem no GBA)
        self.d.load(depois); self.d.wait(4); self.voa("depois")
        self.d.load(depois); self.d.wait(4); self.linha_do_mar("passway", "tidemouth")
        self.linha("baia_de_tidemouth", self.surfa((244, 181)), f"{self.estado()}")       # agua com selvagens
        self.mochila("tidemouth"); self.luta_no_mar("tidemouth")
        for costa, pontos in AGUAS_VIZINHAS:                     # celulas de mar com o header de outra regiao (mar.AGUAS)
            if not self.embarca(costa):
                self.linha(costa, False, "nao embarcou"); continue
            for ponto in pontos:
                nome = f"{costa}_{ponto[0]}_{ponto[1]}"
                if self.surfa(ponto):
                    self.mochila(nome)
                else:
                    self.linha(nome, False, "nao chegou")

    # --- SAVE e CONTINUE ----------------------------------------------------------------------------------------------
    def saves(self):
        for nome in ("antes", "em_cima", "depois"):
            if not self.embarca("breezeport"):
                self.linha(nome, False, "nao embarcou"); continue
            if nome == "antes":
                self.linha(f"{nome}_meio_do_mar", self.surfa((185, 210)), f"{self.estado()}")
            else:
                self.linha_do_mar("breezeport", "passway")
                if nome == "depois":
                    t = self.estado()[0]; self.surfa((t[0] + 5, t[1]))
            self.salva_no_mar(nome)
        for nome in ("prainha_agua", "prainha_linha", "prainha_areia"):
            if not self.embarca("passway"):
                self.linha(nome, False, "nao embarcou"); continue
            if nome == "prainha_linha":
                self.linha_do_mar("passway", "breezeport", nome)
            elif nome == "prainha_areia":
                self.linha(f"{nome}_desembarque", self.desembarca("passway"), f"{self.estado()}")
            self.salva_no_mar(nome)

    def salva_no_mar(self, nome):
        from qa_save import DSV_DIR
        d = self.d
        os.makedirs(DSV_DIR, exist_ok=True)
        e = self.estado()
        d.touch(*SALVAR, 8, 120)
        for _ in range(6):
            d.press("A", 4, 150)
        d.wait(750); self.v.foto(f"{self.pasta}/{nome}_salvou.png"); self.fecha_menu()
        r = subprocess.run([sys.executable, __file__, "--continue", self.rom, self.v.pc, self.pasta, nome, *map(str, e[0]), str(e[1])],
                           capture_output=True, text=True)
        l = [x for x in r.stdout.splitlines() if x.startswith((nome, "    "))]
        print("\n".join(l) if l else r.stdout[-300:] + r.stderr[-900:], flush=True)
        self.ok &= sum(x.endswith(" ok") for x in l) == 4 and not any("FALHOU" in x for x in l)


def continua(rom, pc, pasta, nome, x, z, face):
    from ds_driver import DS
    from qa_visual import headers
    p = Mar.__new__(Mar)
    p.d = d = DS(rom); p.t, p.pasta, p.ok, p.rom = Trilha(rom), pasta, True, rom
    p.v = v = Visita.__new__(Visita); v.d = d; v.pc = pc; v.hdr = headers(rom)
    p.prepara()
    for i in range(200):
        d.wait(60); d.press("START" if i % 2 else "A", 4, 30)
        if i > 10 and d.top_is_field():
            break
    d.wait(200); advance(d, 3)
    p.v.foto(f"{pasta}/{nome}_continue.png")
    for _ in range(3):                                          # o gancho do avatar so dispara quando o jogador anda
        if d.where():
            break
        d.press("LEFT" if nome != "antes" else "RIGHT", 3, 30)
    if not d.where():
        p.linha(f"{nome}_continue", False, "nao entrou no jogo"); return
    t, f, surf = p.estado()
    d0 = abs(t[0] - int(x)) + abs(t[1] - int(z))
    if nome == "prainha_areia":                                 # a pe, na areia: sobe a escada e desce
        ok = d0 <= 2 and not surf
        foi = p.vai(PES) and p.vai(PES[::-1])
        for k in range(4):
            p.linha(f"{nome}_{('continue', 'escada', 'area', 'uma_montagem')[k]}", (ok, foi, p.area_certa(), len(p.montou) == 1)[k],
                    f"salvou em {(int(x), int(z))}, CONTINUE em {t}, surf {surf}, agora em {p.estado()}, montou {p.montou}")
        return
    certa = p.montou and p.montou[-1][0] == p.t.m.area_em((int(x), int(z)))
    p.linha(f"{nome}_continue", d0 <= 2 and surf and certa and len(p.montou) == 1,
            f"salvou em {(int(x), int(z))}, CONTINUE em {t}, surf {surf}, montou {p.montou}")
    de, alvo = {"antes": ("breezeport", "tidemouth"), "prainha_linha": ("breezeport", "passway")}.get(nome, ("passway", "breezeport"))   # cruza a linha e desembarca
    p.linha_do_mar(de, alvo, f"{nome}_continue")
    p.linha(f"{nome}_desembarque", p.desembarca(alvo), f"em {p.estado()}")
    d.wait(120); a, w = quadros(d), d.where()
    p.warp_em((w[1], w[2])); b = quadros(d)
    ruins, k, _ = p.compara(f"{nome}_continue_costa", (w[1], w[2]), a, b)
    p.linha(f"{nome}_costa", not ruins and (k > 0 or alvo == "passway"), f"{k} construcoes {ruins}")


def main(argv):
    if argv[0] == "--continue":
        continua(*argv[1:]); return True
    rom, estado, pasta = argv[:3]
    so = argv[argv.index("--so") + 1] if "--so" in argv else ""
    os.makedirs(pasta, exist_ok=True)
    p = Mar(rom, estado, pasta)
    if "--saves" in argv:
        p.saves()
        print("RESULTADO mar_saves:", "ok" if p.ok else "FALHOU"); return p.ok
    casos = [(f"{a}_{b}_por_{por}" if por else f"{a}_{b}", lambda c=(a, b, por): p.travessia(*c)) for a, b, por in TRAVESSIAS]
    casos = [c for c in casos + [("casa_de_portao", p.casa_de_portao), ("sem_surf", p.sem_surf), ("prainha_a_pe", p.a_pe), ("no_mar", p.no_mar)] if so in c[0]]
    p.ok &= bool(casos)                                         # --so com nome errado nao pode sair ok
    for _, roda in casos:
        roda()
    print("RESULTADO mar:", "ok" if p.ok else "FALHOU")
    return p.ok


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime") and not {"--saves", "--continue"} & set(sys.argv):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(sys.argv[1:]) else 1)
