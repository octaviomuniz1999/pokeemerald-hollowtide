#!/usr/bin/env python3
"""QA das portas de Breezeport (20/12, saida para o "limbo"): cada porta exterior -> interior -> exterior, alguns
passos e entra de novo, registrando mapa e posicao em cada passo (capturas em PASTA, log na saida).

Portas: Centro (e a escada para o 2o andar), Mart, casas R0301 / R0501 / R0601, Teatro (fechado ate os lampioes; com
--festival: artista, 3 lampioes, Teatro aberto antes da Jay, as tres mesas de luz, Jay e as portas de novo depois da insignia) e
a porta decorativa da loja (warp 4, tile bloqueado: nao pode levar a lugar nenhum).
Modos de inicio (sem teleporte nem edicao de memoria):
  ESTADO.dst                 estado carregado (diagnostico; com --de-nevard: o depois_do_nevard.dst do qa_cp03d.py
                             --cap1, e o robo desce a pe Harvestvale -> Route 2 -> Breezeport, lutando)
  --continue                 liga a ROM e entra pelo CONTINUE do save nativo (.dsv do DeSmuME)
Opcoes: --festival (Jay; so antes da insignia), --teatro-aberto (estado depois dos lampioes),
        --salvar (no fim, SAVE pelo menu do jogo e fecha o emulador),
        --diag (recarrega um estado se uma porta falhar, para seguir testando as outras: so diagnostico).
Uso: qa_breezeport_portas.py ROM (ESTADO|--continue) PASTA [--de-nevard] [--festival] [--teatro-aberto] [--salvar] [--diag]
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from ds_driver import DS
from qa_cap1 import goto, face, advance, fight, route_path
from qa_save import save_menu
from lunia_mundo import CELLS, HV, R2, gba

BR = lambda x, y: gba("Brisa", x, y)
BREEZEPORT = 77
NPCS = {BR(x, y) for x, y in [(45, 29), (21, 8), (30, 25), (47, 7), (20, 41), (36, 44), (50, 36), (64, 46), (12, 31),
                              (36, 19), (49, 30)]}
# porta (tile do warp na zona 077) -> (nome, mapa do interior, matriz do interior, tapete de saida, NPCs do interior)
PORTAS = [((120, 192), "centro", 226, 73, (8, 19), {(8, 11), (2, 4), (6, 4), (11, 4), (6, 13), (5, 18)}),
          ((111, 192), "mart", 227, 104, (4, 11), {(2, 6), (11, 6), (7, 10), (2, 4)}),
          ((101, 200), "casa_R0301", 228, 97, (4, 8), set()),
          ((112, 200), "casa_R0501", 229, 97, (4, 8), {(5, 5)}),
          ((101, 207), "casa_R0601", 230, 97, (4, 8), {(5, 5)})]
TEATRO = ((144, 203), "teatro", 138, 91, (7, 17), {(3, 13), (11, 13), (9, 15), (5, 11)})   # Linh, Yumi, cartaz, Jay vencido
PC2, PC2_MATRIZ = 367, 77


class QA:
    def __init__(self, d, rom, out, diag):
        self.d, self.rom, self.out, self.diag = d, rom, out, diag
        self.log, self.falhas, self.n = [], [], 0

    def step(self, tag, extra=""):
        self.n += 1
        w = self.d.where()
        self.d.shot(f"{self.out}/{self.n:03d}_{tag}.png")
        self.log.append((f"{self.n:03d}_{tag}", w, extra))
        print(f"{self.n:03d}_{tag:34} {w}  {extra}", flush=True)
        return w

    def check(self, nome, cond):
        print(f"   {'ok' if cond else 'FALHOU'}: {nome}", flush=True)
        if not cond:
            self.falhas.append(nome)
        return cond

    def fora(self, goal, tag, fight_ok=True):
        try:
            return goto(self.d, self.rom, goal, CELLS, (BREEZEPORT,), self.out, tag, fight_ok=fight_ok,
                        avoid=NPCS, max_steps=600)[1]
        except KeyError:
            print("sem caminho de", self.d.where(), "ate", goal)
            return self.d.where()

    def dentro(self, mapa, matriz, goal, npcs, tag):
        try:
            return goto(self.d, self.rom, goal, [(0, 0)], (mapa,), self.out, tag, avoid=npcs, matrix=matriz)[1]
        except KeyError:
            print("sem caminho de", self.d.where(), "ate", goal)
            return self.d.where()

    def sair(self, mapa):
        """Do tapete de saida: aperta para baixo ate trocar de mapa (o jogador sai da porta e da um passo)."""
        for _ in range(3):
            self.d.press("DOWN", 16, 24)
            self.d.wait(30)
            w = self.d.where()
            if not w or w[0] != mapa:
                break
        self.d.wait(200)

    def escada(self, mapa):
        """Para a direita ate pisar na escada e trocar de mapa (o primeiro toque pode so virar o jogador)."""
        for _ in range(4):
            self.d.press("RIGHT", 16, 24)
            self.d.wait(30)
            w = self.d.where()
            if not w or w[0] != mapa:
                break
        self.d.wait(200)

    def entrar(self, porta):
        self.d.press("UP", 16, 24)
        self.d.wait(200)

    def porta(self, p, fase, pc2=False):
        (x, z), nome, mapa, matriz, tapete, npcs = p
        abaixo = (BREEZEPORT, x, z + 1)
        tag = f"{fase}_{nome}"
        if self.diag:
            self.d.save(f"{self.out}/_antes_{tag}.dst")
        self.fora((x, z + 1), "br")
        w0 = self.step(f"{tag}_1_frente", f"esperado {abaixo}")
        self.entrar(p)
        w1 = self.step(f"{tag}_2_dentro", f"esperado mapa {mapa} em {tapete}")
        ok = self.check(f"{tag}: entra em {mapa}", w1 is not None and w1[0] == mapa and w1[1:] == tapete)
        if ok and pc2:                                     # escada do Centro: 2o andar e volta
            self.dentro(mapa, matriz, (13, 17), npcs, "pc")   # ao lado da escada (o robo nao anda depois do warp)
            self.escada(mapa)
            w = self.step(f"{tag}_2a_segundo_andar", f"esperado {PC2} perto de (14, 10)")
            sobe = self.check(f"{tag}: escada sobe", w is not None and w[0] == PC2 and abs(w[1] - 14) + abs(w[2] - 10) <= 1)
            if sobe:                                       # a chegada desce da escada para (13, 10): volta para a direita
                advance(self.d, 6); self.d.wait(60)        # a recepcionista do 2o andar (HGSS) cumprimenta na chegada
                self.step(f"{tag}_2a_depois_da_recepcionista")
                for _ in range(2):
                    self.dentro(PC2, PC2_MATRIZ, (13, 10), {(4, 4), (8, 4), (12, 4)}, "pc2")
                    self.escada(PC2)
                    if self.d.where() and self.d.where()[0] != PC2:
                        break
            w = self.step(f"{tag}_2b_desceu", f"esperado {mapa} perto de (14, 17)")
            self.check(f"{tag}: escada desce", w is not None and w[0] == mapa and abs(w[1] - 14) + abs(w[2] - 17) <= 1)
        if ok:
            self.d.press("UP", 16, 24)                     # um passo dentro e volta ao tapete
            self.dentro(mapa, matriz, tapete, npcs, "in")
            self.step(f"{tag}_3_no_tapete")
            self.sair(mapa)
        w2 = self.step(f"{tag}_4_saiu", f"esperado {abaixo}")
        ok2 = self.check(f"{tag}: sai em frente a propria porta", w2 == abaixo)
        if ok2:
            self.d.press("DOWN", 16, 24); self.d.press("LEFT", 16, 24); self.d.wait(10)
            self.step(f"{tag}_5_andou")
            self.fora((x, z + 1), "br")
            self.entrar(p)
            w3 = self.step(f"{tag}_6_entrou_de_novo", f"esperado mapa {mapa}")
            if self.check(f"{tag}: entra de novo", w3 is not None and w3[0] == mapa):
                self.sair(mapa)
                w4 = self.step(f"{tag}_7_saiu_de_novo", f"esperado {abaixo}")
                self.check(f"{tag}: sai de novo em frente a porta", w4 == abaixo)
                self.d.press("DOWN", 16, 24); self.d.wait(10)
                self.step(f"{tag}_8_controle", f"esperado {(BREEZEPORT, x, z + 2)} (anda)")
        elif self.diag:
            print("   (diag) recarrega o estado de antes desta porta")
            self.d.load(f"{self.out}/_antes_{tag}.dst"); self.d.wait(30)

    def decorativa(self, fase):
        """Warp 4 (153,209): porta decorativa da loja, tile bloqueado sem comportamento de porta."""
        self.fora((153, 210), "br")
        self.d.press("UP", 16, 24); self.d.wait(120)
        w = self.step(f"{fase}_porta_decorativa", "esperado continuar em (77, 153, 210)")
        self.check(f"{fase}: porta decorativa nao leva a lugar nenhum", w == (BREEZEPORT, 153, 210))

    def teatro_fechado(self, fase):
        self.fora((144, 205), "br")
        self.d.press("UP", 16, 24); self.d.wait(40); self.step(f"{fase}_teatro_fechado")
        advance(self.d, 12); self.d.wait(60)
        w = self.step(f"{fase}_teatro_fechado_depois", "esperado (77, 144, 205)")
        self.check(f"{fase}: Teatro fechado devolve um passo", w == (BREEZEPORT, 144, 205))

    def portas(self, fase, teatro):
        for i, p in enumerate(PORTAS):
            self.porta(p, fase, pc2=(i == 0))
        self.decorativa(fase)
        if teatro:
            self.porta(TEATRO, fase)
        else:
            self.teatro_fechado(fase)

    def ler_lado(self, alvo, tag):
        """Fala com um objeto/placa bloqueado: vai a um vizinho andavel (de preferencia o de baixo) e vira para ele."""
        import collections
        livres = set()
        for dx, dz, lado in ((0, 1, "UP"), (1, 0, "LEFT"), (-1, 0, "RIGHT"), (0, -1, "DOWN")):
            v = (alvo[0] + dx, alvo[1] + dz)
            try:
                route_path(self.rom, (self.d.where()[1], self.d.where()[2]), v, CELLS, NPCS)
            except KeyError:
                continue
            self.fora(v, "br")
            if self.d.where() and self.d.where()[1:] == v:
                face(self.d, lado); self.d.press("A", 4, 60); self.step(tag); advance(self.d, 14); self.d.wait(60)
                return True
        return False

    def festival_e_jay(self):
        d = self.d
        self.fora((142, 206), "br"); face(d, "UP"); d.press("A", 4, 60); self.step("festival_1_artista")
        advance(d, 16); d.wait(60)
        for k, lamp in enumerate(((109, 197), (130, 198), (157, 211))):
            self.ler_lado(lamp, f"festival_{k + 2}_lampiao")
        advance(d, 20); d.wait(120)
        self.step("festival_5_luzes")
        # Teatro aberto, antes da insignia: a porta do jeito das outras
        self.porta(TEATRO, "antes_luzes")
        (x, z), _, mapa, matriz, tapete, npcs = TEATRO
        self.fora((x, z + 1), "br"); self.entrar(TEATRO)
        w = self.step("jay_1_teatro", f"esperado {mapa}")
        if not (w and w[0] == mapa):
            self.check("Teatro aberto para a Jay", False); return
        te = lambda goal, tag: self.dentro(mapa, matriz, goal, npcs, tag)
        for goal, tag in (((10, 11), "jay_2_mesa_C"), ((4, 11), "jay_3_mesa_A")):
            te(goal, "te"); face(d, "UP"); d.press("A", 4, 240); self.step(tag); advance(d, 5); d.wait(60)
        te((7, 11), "te"); face(d, "UP"); d.press("A", 4, 60); self.step("jay_4_mesa_B")   # a cortina abre e a luta comeca
        for _ in range(30):                                # a cortina escurece a tela antes: luta e a tela fora do campo que dura
            d.press("A", 4, 45)
            if not d.top_is_field():
                d.wait(240)
                if not d.top_is_field():
                    break
        d.wait(200); self.step("jay_5_batalha")
        if not d.top_is_field():
            fight(d, 40)
        for i in range(16):
            d.press("B", 4, 45)
            if i in (4, 10):
                self.step(f"jay_6_insignia_{i}")
        from qa_ferralia_saves import objetos
        advance(d, 6); o = objetos(d)
        self.check("Jay vencido, na plateia", (5, 11) in o.values() and (8, 7) not in o.values())
        te(tapete, "te"); self.step("jay_7_tapete")
        self.sair(mapa)
        w = self.step("jay_8_saiu", f"esperado {(BREEZEPORT, x, z + 1)}")
        self.check("depois da Jay: sai do Teatro em frente a porta", w == (BREEZEPORT, x, z + 1))


def boot_continue(d, out):
    for i in range(200):
        d.wait(60)
        d.press("START" if i % 2 else "A", 4, 30)
        if i > 10 and d.top_is_field():
            break
    d.wait(200); advance(d, 3); d.shot(f"{out}/000_continue.png")
    d.press("DOWN", 16, 30); d.press("UP", 16, 30)         # o gancho do avatar so dispara quando o jogador anda


def main(rom, inicio, out):
    os.makedirs(out, exist_ok=True)
    flags = set(sys.argv)
    d = DS(rom)
    q = QA(d, rom, out, "--diag" in flags)
    if inicio == "--continue":
        boot_continue(d, out)
        q.step("continue", "posicao do save")
    else:
        d.load(inicio); d.wait(30)
        q.step("inicio")
    if "--de-nevard" in flags:                             # a pe: Harvestvale -> Route 2 -> Breezeport
        for goal, tag in ((HV(18, 34), "h"), (R2(19, 46), "r2")):
            goto(d, rom, goal, CELLS, (67, 34, 77), out, tag, fight_ok=True, max_steps=700)
        for _ in range(4):
            d.press("DOWN", 16, 24)
        d.wait(80)
        w = q.step("chegada_breezeport", "esperado mapa 77")
        q.check("Breezeport a pe", w is not None and w[0] == BREEZEPORT)
        if "--diag" in flags:
            d.save(f"{out}/breezeport.dst")
    festival = "--festival" in flags
    q.portas("continue" if inicio == "--continue" else "antes", teatro="--teatro-aberto" in flags)
    if festival:
        q.festival_e_jay()
        q.portas("depois_jay", teatro=True)
    if "--salvar" in flags:
        q.fora((120, 193), "br")                           # na frente do Centro: livre para baixo (o CONTINUE anda)
        w = q.step("antes_de_salvar")
        if w != (BREEZEPORT, 120, 193):
            q.check("chegou ao ponto de salvar em Breezeport", False)
        save_menu(d, out, "salvar")
        d.wait(120)
        print("SALVO", w, flush=True)
    print("FALHAS:", q.falhas)
    print("RESULTADO portas de Breezeport:", "ok" if not q.falhas else f"FALHOU ({len(q.falhas)})")
    if "--salvar" in flags:
        d.emu.close()


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--") or a == "--continue"]
    main(*args[:3])
