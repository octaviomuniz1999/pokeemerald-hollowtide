#!/usr/bin/env python3
"""QA do ginasio do Nevard com as 3 comportas (0779-nevard-comportas.patch, comportas.json), jogando de verdade a partir
do estado do quarto (ds_intro.py na mesma ROM), sem teleporte nem edicao de memoria (so leitura da posicao).
Build: build.sh ROM HG hollowtide_ds/patches/content hollowtide_ds/provas/qa_forte (o Tyranitar do qa_forte atravessa o
Cap. 1, como no qa_cp03d --cap1).
Tres lutas obrigatorias (diretor, 23/12): o Marc (corredor da entrada) libera a roda 1, o Josh a 2 e o Tommy a 3.
Prova (sem emulador): com a colisao dos blocos da ROM e as exigencias do script das rodas, tirando qualquer um dos tres
nao ha caminho ate o Nevard; com os tres ha.
Fase 1 (emulador 1): Cap. 1 ate o ginasio (porta trancada antes da irrigacao, aberta depois) -> canal 1 fechado -> roda 1
sem o Marc (recusa, canal fechado) -> derrota para o Marc (o Tyranitar fica no PC de Harvestvale) -> volta com 0 comportas:
a roda continua a recusar -> vence o Marc -> sai e volta (0 comportas; ele nao luta de novo) -> roda 1 -> roda 1 de novo (ja
aberta) -> roda 2 sem o Josh (recusa) -> sai e volta (1 comporta) -> Josh -> roda 2 -> sai e volta (2 comportas) -> SAVE pelo
menu -> fecha o emulador.
Fase 2 (emulador novo): CONTINUE (comportas 1 e 2 abertas, 3 fechada) -> roda 3 sem o Tommy (recusa) -> Tommy -> roda 3 ->
derrota para o Nevard -> volta (3 comportas, tudo como estava) -> vitoria, insignia e TM uma vez -> fala de novo (sem TM)
-> sai e reentra (tudo aberto).
Saves antigos (opcional, NEVARD_SAVES_ANTIGOS=pasta com antigo_0, antigo_1, antigo_2, antigo_3 e antigo_n.dsv, gravados dentro
do ginasio numa ROM de antes de 24/12 sem lutar com o Marc; --grava-antigos os cria): CONTINUE em cada um, sem ficar preso.
Estufa nova (21/12, estufa_nevard.txt): rodas das comportas na parede (o jogador fala de lado), canais de 3 linhas com a
passarela em x 9-11, Marc (10,38), Josh (10,26) e Tommy (10,16) no corredor do meio, Nevard (10,2), tapete (9..11,44).
abrir_ate_o_nevard() faz a ordem real (Marc, roda 1, Josh, roda 2, Tommy, roda 3) para o qa_cp03d --cap1.
Capturas de cada estado na PASTA. Uso: qa_nevard_ginasio.py ROM ESTADO_QUARTO PASTA
"""
import json, os, struct, subprocess, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ds_driver import DS
from qa_cap1 import walk, goto, face, advance, starter_screen, fight
from qa_save import save_menu, dsv
from lunia_mundo import CELLS, D, R1, HV

DAWNMERE, ROUTE1, LAB, HARVESTVALE, GYM = 60, 33, 61, 67, 395
NPCS = {D(23, 18), D(11, 24), D(27, 10), R1(12, 6), R1(22, 25), R1(17, 39), R1(13, 24), R1(21, 25), R1(18, 39),
        HV(11, 6), HV(7, 32)}
# estufa nova (21/12, estufa_nevard.txt, matriz 258: x 0-20, y 0-45): canais 1/2/3 nas linhas 33-35, 21-23 e 9-11, com a
# passarela em x 9-11; tapete da saida em (9..11, 44); palco do Nevard em x 6-14, y 1-3
JOSH, TOMMY, MARC, NEVARD = (10, 26), (10, 16), (10, 38), (10, 2)
JOSH_VEIO, TOMMY_VEIO, MARC_VEIO = (10, 28), (10, 18), (10, 40)                # onde cada um para depois de vir ate o jogador (visao 3)
ALAVANCA = {1: (2, 36), 2: (18, 24), 3: (2, 12)}           # onde o jogador fica para girar cada roda (bg ao lado)
LADO = {1: "LEFT", 2: "RIGHT", 3: "LEFT"}                  # para onde o jogador olha: a roda fica na parede
VOLTA = {"LEFT": "RIGHT", "RIGHT": "LEFT", "UP": "DOWN", "DOWN": "UP"}
CANAL = {1: (10, 36), 2: (10, 24), 3: (10, 12)}            # logo ao sul de cada canal, na coluna da passarela
DEPOIS = {1: (10, 32), 2: (10, 20), 3: (10, 8)}            # 4 passos para cima, do outro lado do canal
ENTRADA, DIANTE_NEVARD = (10, 44), (10, 3)
VISAO = {(10, z + k) for z in (38, 26, 16) for k in (1, 2, 3)}                            # Marc, Josh e Tommy (sul)
LOG = []


def L(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.append(s)


def blocos(rom_path):
    """Blocos do ginasio por estado, lidos da tabela do gancho na ROM (comportas.py) e da matriz 258."""
    import ndspy.rom, ndspy.narc
    from matrix import Matrix
    rom = ndspy.rom.NintendoDSRom.fromFile(rom_path)
    mt = Matrix(ndspy.narc.NARC(rom.getFileByName("a/0/4/1")).files[258])
    tab = None
    for f in rom.files:
        k = f.find(b"HTALTBK1")
        if k >= 0:
            n = struct.unpack_from("<I", f, k + 8)[0]
            tab = [struct.unpack_from("<6H", f, k + 12 + 12 * j) for j in range(n)]
    lds = ndspy.narc.NARC(rom.getFileByName("a/0/6/5")).files
    return mt.land[0], mt.land[1], tab, lds


class Gym:
    def __init__(self, rom):
        self.top, self.bot, self.tab, self.lds = blocos(rom)
        L("tabela do gancho:", self.tab, "fechados:", self.top, self.bot)

    def livres(self, abertas):
        from hgss_seams import perms
        top = self.top; bot = self.bot
        for e in self.tab:                            # mesma regra do gancho: na ordem, a ultima que casa vale
            g = e[2] - self.tab[0][2] + 1             # comporta (flags consecutivas)
            if g in abertas:
                if e[1] == 0: top = e[4]
                else: bot = e[4]
        free = set()
        for cy, b in ((0, top), (1, bot)):
            pm = perms(self.lds[b])
            for ty in range(32):
                for tx in range(32):
                    if not pm[ty * 32 + tx] & 0x8000 and cy * 32 + ty < 48:
                        free.add((tx, cy * 32 + ty))
        return free

    def caminho(self, start, goal, abertas, avoid):
        free = self.livres(abertas) - set(avoid)
        prev = {start: None}; q = collections.deque([start])
        while q:
            c = q.popleft()
            if c == goal:
                break
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (c[0] + dx, c[1] + dy)
                if n in free and n not in prev:
                    prev[n] = c; q.append(n)
        if goal not in prev:
            return None
        path, c = [], goal
        while c:
            path.append(c); c = prev[c]
        return path[::-1]


def prova(g):
    """Sem emulador: nao ha como chegar ao Nevard sem as 3 lutas. Exigencias lidas do script (overlay); colisao, da ROM."""
    import re
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../hollowtide_ds/patches/content/overlay/data/scr_seq/"
                            "scr_seq_0786_T07GYM0101.s"), encoding="utf-8").read()
    pede = {}
    for k in (1, 2, 3):
        corpo = src[src.index(f"scr_seq_T07GYM0101_{k + 2:03d}:"):]
        corpo = corpo[:corpo.index(f"\tsetflag FLAG_HT_NEVARD_GATE_{k}\n")]
        pede[k] = {int(n) for n in re.findall(r"goto_if_not_defeated (\d+)", corpo)}
    quem = {471: ("Marc", MARC), 463: ("Josh", JOSH), 507: ("Tommy", TOMMY)}

    def chega(sem):
        """Abre tudo o que der, vencendo cada treinador ao alcance menos os de sem; True se chega ao Nevard."""
        abertas, venceu = set(), set()
        while True:
            antes = (len(abertas), len(venceu))
            for n, (_, (x, z)) in quem.items():
                if n not in sem and g.caminho(ENTRADA, (x, z + 1), abertas, ()):
                    venceu.add(n)
            for k in (1, 2, 3):
                if pede[k] <= venceu and (k == 1 or k - 1 in abertas) and g.caminho(ENTRADA, ALAVANCA[k], abertas, ()):
                    abertas.add(k)
            if (len(abertas), len(venceu)) == antes:
                return bool(g.caminho(ENTRADA, DIANTE_NEVARD, abertas, ()))
    r = {"com os tres": chega(set()), **{f"sem {quem[n][0]}": chega({n}) for n in quem}}
    L("prova das 3 lutas:", {k: sorted(v) for k, v in pede.items()}, r)
    return r == {"com os tres": True, "sem Marc": False, "sem Josh": False, "sem Tommy": False}


def ande(d, g, goal, abertas, out, tag, avoid=(), lutar=False):
    """Anda dentro do ginasio ate goal pela colisao do estado esperado; se uma batalha comecar, luta (lutar=True) ou para."""
    n = 0
    for _ in range(300):
        w = d.where()
        if not d.top_is_field():
            if not lutar:
                L(tag, "batalha inesperada"); return False
            d.shot(f"{out}/{tag}_batalha_{n}.png"); n += 1; fight(d, 40); advance(d, 8); continue
        if not w or w[0] != GYM:
            return False
        cur = (w[1], w[2])
        if cur == goal:
            return True
        p = g.caminho(cur, goal, abertas, set(avoid) | {JOSH, TOMMY, MARC, NEVARD})
        if not p or len(p) < 2:
            L(tag, "sem caminho de", cur, "ate", goal); return False
        k = {(1, 0): "RIGHT", (-1, 0): "LEFT", (0, 1): "DOWN", (0, -1): "UP"}[(p[1][0] - cur[0], p[1][1] - cur[1])]
        d.press(k, 16, 24)
    return False


def passo(d, k):
    antes = d.where(); d.press(k, 16, 24); d.wait(10); return antes, d.where()


def mexe(d):
    d.press("DOWN", 4, 10); d.press("UP", 4, 20); d.wait(10)    # vira sem andar: o gancho do avatar atualiza


def le(d, out, tag, espera=40, lado="UP"):
    """Aperta A virado para lado; guarda a fala (caixa visivel) e fecha."""
    face(d, lado); d.press("A", 4, 30)
    vis = False
    for i in range(espera):
        d.wait(10)
        if d.box_visible():
            d.wait(260); vis = True; break
    d.shot(f"{out}/{tag}.png")
    advance(d, 6); d.wait(30)
    return vis


def comporta(d, out, tag, lado="UP"):
    """Roda da comporta (bg na parede, ao lado do jogador): A, tela preta do recarregamento, fala; devolve se a fala apareceu."""
    face(d, lado); d.press("A", 4, 30)
    vis = False
    for i in range(80):
        d.wait(10)
        if d.box_visible():
            d.wait(260); vis = True; break
    d.shot(f"{out}/{tag}.png")
    advance(d, 6); d.wait(30)
    d.press(VOLTA[lado], 16, 24); d.press(lado, 16, 24); d.wait(10)    # um passo de verdade: o ponteiro do avatar muda no warp
    return vis


def atravessa(d, n=4):
    """Tenta subir n tiles; devolve (antes, depois)."""
    a = d.where()
    for _ in range(n):
        d.press("UP", 16, 24)
    d.wait(10); b = d.where()
    for _ in range(max(0, a[2] - b[2])):                 # volta so o que andou
        d.press("DOWN", 16, 24)
    d.wait(10)
    return a, b


def chegar(d, rom, out):
    """Cap. 1 ate dentro do ginasio, como o qa_cp03d (passos 1-25): devolve (fechado_antes, aberto_depois)."""
    log = []

    def step(tag, extra=""):
        w = d.where(); log.append((tag, w, extra)); d.shot(f"{out}/cap1_{tag}.png"); print(tag, w, flush=True)
        if os.environ.get("QA_DEV_ESTADOS"):              # so desenvolvimento: estado em cada passo
            d.save(f"{os.environ['QA_DEV_ESTADOS']}/{tag}.dst")
        return w

    def go(goal, tag, fight_ok=False):
        try:
            return goto(d, rom, goal, CELLS, (DAWNMERE, ROUTE1, HARVESTVALE, 34, 35, 77), out, tag, fight_ok=fight_ok,
                        avoid=NPCS)[0]
        except KeyError:
            print("sem caminho de", d.where(), "ate", goal)
        return 0

    def ler(tag, lado="UP"):
        face(d, lado); d.press("A", 4, 60); d.wait(40); step(tag); advance(d, 8); d.wait(30)

    walk(d, ["UP", "UP", "LEFT", "LEFT", "LEFT", "UP", "LEFT", "LEFT"]); d.wait(200)
    advance(d, 45); d.wait(60)
    walk(d, ["DOWN"] * 8, stop_map=DAWNMERE); d.wait(200); advance(d, 6)
    step("1_porta_da_casa", "esperado desenho (4, 12): um passo abaixo da porta do GBA (2,9)")
    go(D(11, 20), "c"); ler("2_placa_da_casa")
    go(D(32, 21), "c"); d.press("RIGHT", 16, 24); d.wait(40)
    step("3_trava_leste")
    advance(d, 25); d.wait(90)
    step("4_depois_da_trava", "esperado GBA x 32 (um passo para oeste da saida 33)")
    go(D(15, 10), "c"); ler("5_placa_do_lab")
    go(D(13, 10), "c")
    walk(d, ["UP"] * 4, stop_map=LAB); d.wait(200)
    step("6_lab")
    walk(d, ["UP"] * 8 + ["RIGHT"] * 2 + ["UP"])
    d.press("A", 4, 60)
    for _ in range(60):
        if starter_screen(d):
            break
        d.press("A", 4, 50)
    for _ in range(6):
        if not starter_screen(d):
            break
        d.wait(300); d.press("A", 4, 120)
        d.touch(128, 110, 8, 150); d.touch(128, 110, 8, 150)
        for _ in range(10):
            d.wait(30)
    for _ in range(40):
        d.wait(30)
    advance(d, 70); step("7_inicial")
    walk(d, ["LEFT", "LEFT"] + ["DOWN"] * 9, stop_map=DAWNMERE); d.wait(200); advance(d, 4)
    step("8_saida_do_lab", "esperado desenho (15, 11): abaixo da porta do laboratorio")
    go(D(23, 19), "c"); ler("9_guia")
    go(D(32, 21), "c")
    for _ in range(5):
        d.press("RIGHT", 16, 24)
    d.wait(60); step("10_route1")
    # Route 1 (etapa 4): eventos nas posicoes do Route101 do GBA (origem (36,19) no desenho)
    go(R1(7, 22), "c"); ler("11_placa_norte")
    go(R1(11, 6), "c"); ler("12_andarilho", "RIGHT")
    go(R1(13, 25), "c"); ler("13_potion")
    def visao(goal, tag):
        """Anda ate o tile na visao do treinador; a batalha comeca depois que o treinador vem ate o jogador."""
        n = go(goal, tag, fight_ok=True)
        for _ in range(12):
            d.wait(60)
            if not d.top_is_field():
                d.shot(f"{out}/{tag}_batalha_{n}.png"); fight(d); advance(d, 10); n += 1
                break
            d.press("B", 4, 20)
        return n
    nk = visao(R1(20, 25), "kai"); d.wait(60); step("14_kai", f"batalhas: {nk}")
    nm = visao(R1(19, 39), "min"); d.wait(60); step("15_min", f"batalhas: {nm}")
    go(R1(36, 46), "c", fight_ok=True); ler("15b_apricorn", "RIGHT"); advance(d, 6)   # arvore do GBA (37,46): Apricorn
    go(R1(6, 49), "c", fight_ok=True); ler("16_placa_sul")
    # Harvestvale (etapa 5, so o mapa e as construcoes; os eventos ainda estao nas posicoes do prototipo)
    # Harvestvale (etapa 5): eventos nas posicoes do OldaleTown do GBA (origem (37,72) no desenho)
    go(HV(9, 4), "c", fight_ok=True); d.wait(60)
    d.press("DOWN", 16, 24); d.wait(60)                 # linha 5 (GBA 2, descida 3): o fazendeiro chama (Palm072_Arrival)
    step("17_harvestvale_chegada"); advance(d, 12); d.wait(40)
    go(HV(12, 12), "c"); ler("18_placa_boas_vindas")
    go(HV(5, 23), "c"); d.press("UP", 16, 24); d.wait(40)
    step("19_ginasio_fechado"); advance(d, 12); d.wait(60)
    step("20_depois_do_ginasio", "esperado desenho (42, 95): um passo para baixo")
    go(HV(7, 33), "c"); face(d, "UP"); d.press("A", 4, 60)
    nr = 0
    for _ in range(30):                                  # recruta: fala, batalha (treinador 483), volta ao campo
        d.wait(40)
        if not d.top_is_field():
            d.shot(f"{out}/recruta_batalha.png"); fight(d); advance(d, 12); nr += 1
            break
        d.press("A", 4, 30)
    d.wait(60); step("21_recruta", f"batalhas: {nr}"); advance(d, 6)
    go(HV(26, 23), "c"); ler("22_valvula", "RIGHT"); advance(d, 10)
    go(HV(18, 34), "c"); d.press("DOWN", 16, 24); d.wait(40)
    step("23_saida_sul_fechada"); advance(d, 12); d.wait(60)
    step("24_depois_da_saida_sul", "esperado desenho (55, 106): um passo para cima")
    go(HV(5, 23), "c")
    walk(d, ["UP"] * 3, stop_map=GYM); d.wait(200)
    step("25_ginasio_aberto")
    r = dict((t, w) for t, w, _ in log)
    return r["20_depois_do_ginasio"] == (HARVESTVALE, *HV(5, 23)), bool(r["25_ginasio_aberto"]) and r["25_ginasio_aberto"][0] == GYM



R = {}                                                    # resultados (fase -> json na PASTA)


def sair(d, g, out, tag, abertas, avoid=()):
    """Anda ate o tapete da saida e aperta para baixo ate trocar de mapa (o tapete 0x65 so leva com o direcional)."""
    ande(d, g, ENTRADA, abertas, out, tag, avoid=avoid)
    for _ in range(4):
        d.press("DOWN", 16, 24)
        w = d.where()
        if w and w[0] != GYM:
            break
    d.wait(200)
    return d.where()


def sair_e_voltar(d, g, out, tag, abertas, avoid=()):
    """Sai pela porta do ginasio para Harvestvale e entra de novo."""
    fora = sair(d, g, out, tag, abertas, avoid)
    d.shot(f"{out}/{tag}_a_harvestvale.png")
    walk(d, ["UP"] * 3, stop_map=GYM); d.wait(200); mexe(d)
    d.shot(f"{out}/{tag}_b_de_volta.png")
    return fora, d.where()


def treinador(d, g, out, tag, alvo, abertas, avoid):
    """Entra na visao do treinador (alvo) e luta; devolve quantas batalhas."""
    n = 0
    ande(d, g, alvo, abertas, out, tag, avoid=avoid, lutar=True)
    for _ in range(15):
        d.wait(60)
        if not d.top_is_field():
            d.shot(f"{out}/{tag}_batalha.png"); fight(d, 40); n += 1; advance(d, 10); break
        d.press("B", 4, 20)
    d.wait(60); mexe(d); d.shot(f"{out}/{tag}_depois.png")
    return n


def roda(d, g, out, tag, k, abertas, avoid=()):
    """Vai ate a roda k e gira (A); devolve se a fala apareceu."""
    ande(d, g, ALAVANCA[k], abertas, out, tag, avoid=avoid)
    return comporta(d, out, tag, LADO[k])


def canal(d, g, out, k, abertas, avoid=()):
    """Vai ate o sul do canal k e tenta atravessar (UP x4): devolve (fechado, aberto) pela posicao."""
    ande(d, g, CANAL[k], abertas, out, "g", avoid=avoid)
    a, b = atravessa(d)
    return a == b and a[1:] == CANAL[k], b[1:] == DEPOIS[k], (a, b)


def abrir_ate_o_nevard(d, rom, out, tag="gym"):
    """Para o qa_cp03d --cap1 (e o --dev): de dentro do ginasio fechado, a ordem real: Marc, roda 1, Josh,
    roda 2, Tommy, roda 3 e o Nevard. Devolve (batalhas no caminho, chegou diante do Nevard)."""
    g = Gym(rom); mexe(d); n = 0
    n += treinador(d, g, out, f"{tag}_marc", (10, 41), set(), VISAO - {(10, 41)})
    roda(d, g, out, f"{tag}_roda1", 1, set(), avoid=VISAO | {MARC_VEIO})
    n += treinador(d, g, out, f"{tag}_josh", (10, 29), {1}, VISAO - {(10, 29)})
    roda(d, g, out, f"{tag}_roda2", 2, {1}, avoid=VISAO | {JOSH_VEIO})
    ande(d, g, DEPOIS[2], {1, 2}, out, tag, avoid=VISAO | {JOSH_VEIO})
    n += treinador(d, g, out, f"{tag}_tommy", (10, 19), {1, 2}, VISAO - {(10, 19)})
    roda(d, g, out, f"{tag}_roda3", 3, {1, 2}, avoid=VISAO | {TOMMY_VEIO})
    ok = ande(d, g, DIANTE_NEVARD, {1, 2, 3}, out, tag, avoid=VISAO | {TOMMY_VEIO})
    return n, ok


def fase1(rom, estado, out):
    d = DS(rom); d.load(estado); d.wait(30)
    if "--de-dentro" in sys.argv:                         # so desenvolvimento: estado ja dentro do ginasio
        R["porta_trancada_antes"], R["porta_aberta_depois"] = True, True
    else:
        R["porta_trancada_antes"], R["porta_aberta_depois"] = chegar(d, rom, out)
        if not R["porta_aberta_depois"]:
            L("Cap. 1 nao chegou ao ginasio:", d.where()); return
    g = Gym(rom); mexe(d)
    d.shot(f"{out}/g01_entrada.png"); R["entrada"] = d.where(); L("entrada", d.where())
    R["ordem_canal1_fechado"], _, ab = canal(d, g, out, 1, set(), avoid=VISAO); d.shot(f"{out}/g02_canal1_fechado.png")
    L("canal 1 fechado (UP x4):", ab)
    V = VISAO
    R["c1_sem_marc_fala"] = roda(d, g, out, "g02b_comporta1_sem_marc", 1, set(), avoid=V)
    R["c1_sem_marc_fechada"], _, ab = canal(d, g, out, 1, set(), avoid=V); L("comporta 1 sem o Marc:", ab)
    perde_para_o_marc(d, g, rom, out)
    R["marc"] = treinador(d, g, out, "g02d_marc", (10, 41), set(), V - {(10, 41)})
    fora, volta = sair_e_voltar(d, g, out, "g02e_saida_0", set(), avoid=V | {MARC_VEIO})
    R["reentra_0"] = bool(fora and fora[0] == HARVESTVALE and volta and volta[0] == GYM); L("sai e volta, 0 comportas:", fora, volta)
    R["marc_nao_luta_de_novo"] = ande(d, g, (10, 39), set(), out, "g02f_marc_vencido")
    R["reentra_0_canal1_fechado"], _, ab = canal(d, g, out, 1, set()); L("0 comportas, canal 1:", ab)
    R["c1_fala"] = roda(d, g, out, "g03_comporta1_fala", 1, set()); d.shot(f"{out}/g04_comporta1_aberta.png")
    _, R["c1_aberta"], ab = canal(d, g, out, 1, {1}); L("comporta 1 -> UP x4:", ab)
    ande(d, g, ALAVANCA[1], {1}, out, "g")
    R["c1_ja_aberta_fala"] = le(d, out, "g05_comporta1_ja_aberta", lado=LADO[1])
    R["c2_sem_josh_fala"] = roda(d, g, out, "g06_comporta2_sem_josh", 2, {1}, avoid=VISAO)
    R["c2_sem_josh_fechada"], _, ab = canal(d, g, out, 2, {1}, avoid=VISAO); L("comporta 2 sem o Josh:", ab)
    fora, volta = sair_e_voltar(d, g, out, "g07_saida", {1}, avoid=VISAO)
    R["saida_e_volta"] = bool(fora and fora[0] == HARVESTVALE and volta and volta[0] == GYM); L("sai e volta:", fora, volta)
    R["volta_c1_aberta"] = ande(d, g, DEPOIS[1], {1}, out, "g")
    R["volta_c2_fechada"], _, ab = canal(d, g, out, 2, {1}, avoid=VISAO); L("depois de voltar, comporta 2:", ab)
    R["josh"] = treinador(d, g, out, "g08_josh", (10, 29), {1}, VISAO - {(10, 29)})
    R["c2_fala"] = roda(d, g, out, "g09_comporta2_fala", 2, {1}, avoid=VISAO | {JOSH_VEIO})
    d.shot(f"{out}/g10_comporta2_aberta.png")
    _, R["c2_aberta"], ab = canal(d, g, out, 2, {1, 2}, avoid=VISAO | {JOSH_VEIO}); L("comporta 2 -> UP x4:", ab)
    fora, volta = sair_e_voltar(d, g, out, "g10b_saida_2", {1, 2}, avoid=VISAO | {JOSH_VEIO})
    R["reentra_2"] = bool(fora and fora[0] == HARVESTVALE and volta and volta[0] == GYM); L("sai e volta, 2 comportas:", fora, volta)
    _, R["reentra_2_aberta"], ab = canal(d, g, out, 2, {1, 2}, avoid=VISAO); L("2 comportas, canal 2:", ab)
    save_menu(d, out, "g11_save"); d.wait(60); mexe(d)
    R["pos_salva"] = d.where(); L("salvo em", R["pos_salva"], dsv(rom)[1])
    json.dump(R, open(f"{out}/fase1.json", "w"))
    d.emu.close()



PC_MAPA = 69                                             # MAP_T21PC0101 (Centro Pokemon de Harvestvale)


def ir(d, alvo, mapa):
    """Anda em linha reta (y ate a linha 14, x, depois y) num interior sem obstaculo no caminho."""
    for _ in range(40):
        w = d.where()
        if not w or w[0] != mapa or (w[1], w[2]) == alvo:
            break
        if w[2] > 14 and w[1] != alvo[0]:
            k = "UP"
        elif w[1] != alvo[0]:
            k = "RIGHT" if w[1] < alvo[0] else "LEFT"
        else:
            k = "UP" if w[2] > alvo[1] else "DOWN"
        d.press(k, 16, 24)
    return d.where()


def pc(d, out, tag, operacao):
    """PC do Centro (11,12): Someone's PC -> Deposit (operacao "deposit") ou Withdraw ("withdraw") do primeiro Pokemon."""
    ir(d, (11, 13), PC_MAPA); d.press("UP", 4, 40)
    for w in (100, 100, 130, 130, 100, 100, 130):         # liga, qual PC, Someone's PC, sistema, menu de operacoes
        d.press("A", 4, w)
    if operacao == "withdraw":
        d.press("RIGHT", 4, 40)
    d.shot(f"{out}/{tag}_a_menu.png")
    d.press("A", 4, 200); d.shot(f"{out}/{tag}_b_caixa.png")
    d.press("A", 4, 60); d.shot(f"{out}/{tag}_c_escolhido.png")
    d.press("A", 4, 90)
    if operacao == "deposit":                             # "Deposit where?" -> Box 1
        d.press("A", 4, 90)
    d.shot(f"{out}/{tag}_d_feito.png")
    for _ in range(12):
        d.press("B", 4, 60)
        if d.top_is_field() and not d.box_visible():
            break
    advance(d, 4); d.wait(30)


def curar(d, out, tag):
    ir(d, (8, 13), PC_MAPA); d.press("UP", 4, 40)
    for w in (100, 100, 100, 130):                        # fala, "rest your Pokemon?" -> YES
        d.press("A", 4, w)
    d.wait(300); d.shot(f"{out}/{tag}.png")
    advance(d, 10); d.wait(30)


def sair_do_pc(d):
    ir(d, (8, 18), PC_MAPA)
    for _ in range(3):
        d.press("DOWN", 16, 24)
        w = d.where()
        if w and w[0] != PC_MAPA:
            break
    d.wait(200); mexe(d)


def ate_o_ginasio(d, rom, out, tag):
    goto(d, rom, HV(5, 23), CELLS, (HARVESTVALE,), out, tag, avoid={HV(11, 6), HV(7, 32)})
    walk(d, ["UP"] * 4, stop_map=GYM); d.wait(200); mexe(d)
    return d.where()


def ate_o_pc(d, rom, out, tag):
    goto(d, rom, HV(12, 23), CELLS, (HARVESTVALE,), out, tag, avoid={HV(11, 6), HV(7, 32)})
    walk(d, ["UP"] * 4, stop_map=PC_MAPA); d.wait(200); mexe(d)
    return d.where()


def falar_nevard(d):
    face(d, "UP"); d.press("A", 4, 60)
    for _ in range(25):
        d.press("A", 4, 45)
        if not d.top_is_field():
            return True
    return False


def perder(d, out, tag, turnos=60):
    """So o inicial (o Tyranitar ficou no PC): usa so o golpe de status (Leer, 2o botao) ate desmaiar."""
    from qa_cap1 import MOVES
    for t in range(turnos):
        for _ in range(6):
            d.press("B", 4, 30)
        if d.top_is_field():
            return t
        if t == 1:
            d.shot(f"{out}/{tag}.png")
        d.touch(128, 90, 6, 60); d.touch(*MOVES[1], 6, 60)
        for _ in range(10):
            d.press("B", 4, 40)
    return -1


def paginas(d, out=None, tag="", n=12):
    """Conta as paginas de fala ate a caixa sumir: espera cada pagina terminar de escrever e passa com B (nao fala de novo)."""
    k = 0
    for _ in range(n):
        d.wait(90)
        if not d.box_visible():
            break
        k += 1
        if out:
            d.shot(f"{out}/{tag}_p{k}.png")
        d.press("B", 4, 30)
    return k


def perde_para_o_marc(d, g, rom, out):
    """Derrota para o Marc: o Tyranitar fica no PC, o inicial vai so; acorda no Centro, busca o Tyranitar e volta."""
    sair(d, g, out, "g", set(), avoid=VISAO); mexe(d)
    ate_o_pc(d, rom, out, "hv"); pc(d, out, "g02c_pc_deposita", "deposit"); curar(d, out, "g02c_pc_cura"); sair_do_pc(d)
    ate_o_ginasio(d, rom, out, "hv")
    ande(d, g, (10, 42), set(), out, "g", avoid=VISAO)
    d.press("UP", 16, 24)
    for _ in range(40):
        d.wait(30)
        if not d.top_is_field():
            break
        if d.box_visible():
            d.press("B", 4, 20)
    d.wait(200); R["marc_derrota_turnos"] = perder(d, out, "g02c_marc_derrota_batalha")
    d.wait(300); advance(d, 20); d.wait(200)
    d.press("DOWN", 16, 30); d.press("UP", 16, 30); d.wait(10)
    w = R["marc_derrota_acordou"] = d.where(); L("derrota para o Marc em", R["marc_derrota_turnos"], "turnos; acordou em", w)
    if w and w[0] == PC_MAPA:
        pc(d, out, "g02c_pc_retira", "withdraw"); pc(d, out, "g02c_pc_deposita_inicial", "deposit")
        pc(d, out, "g02c_pc_retira_inicial", "withdraw"); sair_do_pc(d)     # o Tyranitar passa a ser o primeiro
    L("de volta ao ginasio:", ate_o_ginasio(d, rom, out, "hv"))
    R["derrota_marc_ainda_pede"] = roda(d, g, out, "g02c_comporta1_ainda_pede", 1, set(), avoid=VISAO)
    R["derrota_marc_canal_fechado"], _, ab = canal(d, g, out, 1, set(), avoid=VISAO); L("depois da derrota, canal 1:", ab)


def continuar(rom):
    d = DS(rom); L("dsv ao abrir:", dsv(rom)[1])
    for i in range(200):
        d.wait(60); d.press("START" if i % 2 else "A", 4, 30)
        if i > 10 and d.top_is_field():
            break
    d.wait(200); advance(d, 3)
    return d


def grava_antigos(rom, estado_dentro, out):
    """Na ROM de ANTES de 24/12, de um estado dentro do ginasio fechado: grava antigo_0..3 e antigo_n.dsv sem lutar com o Marc."""
    import shutil
    os.makedirs(out, exist_ok=True)
    d = DS(rom); d.load(estado_dentro); d.wait(30); mexe(d); g = Gym(rom)
    def grava(n):
        save_menu(d, out, f"antigo_{n}"); d.wait(300)
        for _ in range(6):                                # "You saved...", depois o menu
            d.press("B", 4, 60)
        d.wait(60); mexe(d)
        shutil.copy(dsv(rom)[0], f"{out}/antigo_{n}.dsv"); L("gravado", n, d.where(), dsv(rom)[1])
    longe = VISAO                                         # o lugar novo do Marc e livre no mapa antigo: so um desvio a mais
    grava("0")
    L(roda(d, g, out, "a1", 1, set())); grava("1")
    L(treinador(d, g, out, "a_josh", (10, 29), {1}, longe - {(10, 29)}))
    L(roda(d, g, out, "a2", 2, {1}, avoid=longe | {JOSH_VEIO}), ande(d, g, DEPOIS[2], {1, 2}, out, "a", avoid=longe | {JOSH_VEIO})); grava("2")
    L(treinador(d, g, out, "a_tommy", (10, 19), {1, 2}, longe - {(10, 19)}))
    L(roda(d, g, out, "a3", 3, {1, 2}, avoid=longe | {TOMMY_VEIO}), ande(d, g, DEPOIS[3], {1, 2, 3}, out, "a", avoid=longe | {TOMMY_VEIO})); grava("3")
    ande(d, g, DIANTE_NEVARD, {1, 2, 3}, out, "a", avoid=longe | {TOMMY_VEIO}); falar_nevard(d); d.wait(200); fight(d, 40)
    for _ in range(16):
        d.press("B", 4, 45)
    advance(d, 20); mexe(d); grava("n")


def antigo(rom, out, n):
    """Um save antigo (ja copiado para o .dsv da ROM): CONTINUE e segue jogando. Imprime ANTIGO n ok/FALHOU."""
    d = continuar(rom)
    for k in (("UP", "DOWN") if n == "0" else ("DOWN", "UP")):      # o antigo_0 foi salvo no tapete: para baixo ele sairia
        d.press(k, 16, 30)
    d.wait(10)
    g = Gym(rom); w = d.where(); d.shot(f"{out}/antigo_{n}_continue.png"); L("antigo", n, "CONTINUE em", w)
    ab = {"0": set(), "1": {1}, "2": {1, 2}, "3": {1, 2, 3}, "n": {1, 2, 3}}[n]
    c = {}
    if n == "0":
        c["pede_o_marc"] = roda(d, g, out, "antigo_0_roda1", 1, ab, avoid=VISAO)
        c["fechado"], _, _ = canal(d, g, out, 1, ab, avoid=VISAO)
        c["marc"] = treinador(d, g, out, "antigo_0_marc", (10, 41), ab, VISAO - {(10, 41)}) == 1
        c["abre"] = roda(d, g, out, "antigo_0_abre", 1, ab, avoid=VISAO | {MARC_VEIO})
        _, c["passa"], _ = canal(d, g, out, 1, {1}, avoid=VISAO | {MARC_VEIO})
    elif n in "123":
        c["passa_no_continue"] = canal(d, g, out, int(n), ab, avoid=VISAO)[1]
        fora, volta = sair_e_voltar(d, g, out, f"antigo_{n}_saida", ab, avoid=VISAO)
        c["sai_e_volta"] = bool(fora and fora[0] == HARVESTVALE and volta and volta[0] == GYM)
        for k in sorted(ab):
            c[f"canal_{k}"] = canal(d, g, out, k, ab, avoid=VISAO)[1]
        if n == "1":
            c["josh"] = treinador(d, g, out, "antigo_1_josh", (10, 29), ab, VISAO - {(10, 29)}) == 1
            c["roda2"] = roda(d, g, out, "antigo_1_roda2", 2, ab, avoid=VISAO | {JOSH_VEIO})
            c["canal_2"] = canal(d, g, out, 2, {1, 2}, avoid=VISAO | {JOSH_VEIO})[1]
        if n == "2":
            c["tommy"] = treinador(d, g, out, "antigo_2_tommy", (10, 19), ab, VISAO - {(10, 19)}) == 1
            c["roda3"] = roda(d, g, out, "antigo_2_roda3", 3, ab, avoid=VISAO | {TOMMY_VEIO})
            c["canal_3"] = canal(d, g, out, 3, {1, 2, 3}, avoid=VISAO | {TOMMY_VEIO})[1]
        if n == "3":
            c["nevard"] = ande(d, g, DIANTE_NEVARD, ab, out, "antigo_3_nevard", avoid=VISAO) and falar_nevard(d)
    else:                                                 # Nevard vencido: atravessa a visao dos tres sem nenhuma luta
        fora, volta = sair_e_voltar(d, g, out, "antigo_n_saida", ab)
        c["sai_e_volta"] = bool(fora and fora[0] == HARVESTVALE and volta and volta[0] == GYM)
        c["visao_do_marc"] = ande(d, g, (10, 39), ab, out, "antigo_n_marc")
        c["roda1_aberta"] = le(d, out, "antigo_n_roda1", lado="LEFT") if ande(d, g, ALAVANCA[1], ab, out, "a") else False
        c["visao_do_josh"] = ande(d, g, (10, 27), ab, out, "antigo_n_josh")
        c["visao_do_tommy"] = ande(d, g, (10, 17), ab, out, "antigo_n_tommy")
        c["nevard_sem_luta"] = ande(d, g, DIANTE_NEVARD, ab, out, "a") and le(d, out, "antigo_n_nevard") and d.top_is_field()
    L("antigo", n, c)
    print(f"ANTIGO {n}", "ok" if all(c.values()) else "FALHOU " + " ".join(k for k, v in c.items() if not v))


def fase2(rom, out):
    R.update(json.load(open(f"{out}/fase1.json")))
    d = continuar(rom)
    d.press("DOWN", 16, 30); d.press("UP", 16, 30); d.wait(10)   # o gancho do avatar so dispara quando o jogador anda
    g = Gym(rom)
    R["continue_pos"] = d.where(); d.shot(f"{out}/g12_continue.png"); L("CONTINUE em", R["continue_pos"])
    a, b = atravessa(d); R["continue_c2_aberta"] = b[1:] == DEPOIS[2]; L("CONTINUE, comporta 2:", a, b)
    R["continue_c1_aberta"] = ande(d, g, (10, 37), {1, 2}, out, "g", avoid=VISAO)   # volta pela passarela 1
    R["continue_c3_fechada"], _, ab = canal(d, g, out, 3, {1, 2}, avoid=VISAO); L("CONTINUE, comporta 3:", ab)
    R["c3_sem_tommy_fala"] = roda(d, g, out, "g13_comporta3_sem_tommy", 3, {1, 2}, avoid=VISAO)
    R["c3_sem_tommy_fechada"], _, ab = canal(d, g, out, 3, {1, 2}, avoid=VISAO); L("comporta 3 sem o Tommy:", ab)
    R["tommy"] = treinador(d, g, out, "g14_tommy", (10, 19), {1, 2}, VISAO - {(10, 19)})
    R["c3_fala"] = roda(d, g, out, "g15_comporta3_fala", 3, {1, 2}, avoid=VISAO | {TOMMY_VEIO})
    d.shot(f"{out}/g16_comporta3_aberta.png")
    _, R["c3_aberta"], ab = canal(d, g, out, 3, {1, 2, 3}, avoid=VISAO | {TOMMY_VEIO}); L("comporta 3 -> UP x4:", ab)
    if os.environ.get("QA_DEV_ESTADOS"):
        d.save(f"{os.environ['QA_DEV_ESTADOS']}/antes_pc.dst"); json.dump(R, open(f"{out}/fase2a.json", "w"))
    fase2b(d, g, rom, out)


def fase2b(d, g, rom, out):
    # derrota: o Tyranitar do qa_forte fica no PC de Harvestvale e o inicial vai sozinho
    sair(d, g, out, "g", {1, 2, 3}, avoid=VISAO | {TOMMY_VEIO}); mexe(d)
    L("no PC:", ate_o_pc(d, rom, out, "hv")); pc(d, out, "g17_pc_deposita", "deposit")
    curar(d, out, "g17_pc_cura"); sair_do_pc(d)
    L("de volta ao ginasio:", ate_o_ginasio(d, rom, out, "hv"))
    R["ate_nevard_1"] = ande(d, g, DIANTE_NEVARD, {1, 2, 3}, out, "g", avoid=VISAO)
    d.shot(f"{out}/g17b_diante_do_nevard.png")
    R["nevard_1_batalha"] = falar_nevard(d); d.wait(200)
    turnos = perder(d, out, "g18_nevard_derrota_batalha")
    d.wait(300); advance(d, 20); d.wait(200)
    d.press("DOWN", 16, 30); d.press("UP", 16, 30); d.wait(10)   # passo de verdade: o avatar e outro depois do apagao
    R["derrota_turnos"] = turnos; R["depois_da_derrota"] = d.where(); d.shot(f"{out}/g19_depois_da_derrota.png")
    L("derrota em", turnos, "turnos; acordou em", R["depois_da_derrota"])
    if R["depois_da_derrota"] and R["depois_da_derrota"][0] == PC_MAPA:
        pc(d, out, "g20_pc_retira", "withdraw")        # o Tyranitar volta (vai para o fim da equipe)
        pc(d, out, "g20_pc_deposita_inicial", "deposit")   # e o inicial fica (o Tyranitar lidera)
        sair_do_pc(d)
    L("de volta ao ginasio:", ate_o_ginasio(d, rom, out, "hv")); d.shot(f"{out}/g21_volta_depois_da_derrota.png")
    R["volta_depois_derrota_tudo_aberto"] = ande(d, g, DIANTE_NEVARD, {1, 2, 3}, out, "g", avoid=VISAO)
    R["nevard_2_batalha"] = falar_nevard(d); d.wait(200); d.shot(f"{out}/g22_nevard_vitoria_batalha.png")
    if not d.top_is_field():
        fight(d, 40)
    for i in range(16):
        d.press("B", 4, 45)
        if i in (3, 8, 13):
            d.shot(f"{out}/g23_insignia_tm_{i:02d}.png")
    advance(d, 20); mexe(d)
    R["depois_vitoria"] = d.where()
    face(d, "UP"); d.press("A", 4, 60)
    R["fala_de_novo_paginas"] = paginas(d, out, "g24_fala_de_novo"); d.shot(f"{out}/g24_fala_de_novo_fim.png")
    fora, volta = sair_e_voltar(d, g, out, "g25_reentrada", {1, 2, 3}, avoid=VISAO)
    R["reentrada"] = bool(fora and fora[0] == HARVESTVALE and volta and volta[0] == GYM)
    R["reentrada_tudo_aberto"] = ande(d, g, DEPOIS[2], {1, 2, 3}, out, "g", avoid=VISAO)
    _, R["reentrada_c3_aberta"], ab = canal(d, g, out, 3, {1, 2, 3}, avoid=VISAO)
    d.shot(f"{out}/g26_reentrada_comporta3.png")
    json.dump(R, open(f"{out}/fase2.json", "w"))


def main(rom, estado, out):
    os.makedirs(out, exist_ok=True)
    retoma = os.environ.get("NEVARD_RETOMA") and os.path.exists(f"{out}/fase1.json")   # fase 1 pronta (e o .dsv dela no lugar)
    for f in ("fase1.json", "fase2.json")[1 if retoma else 0:]:
        if os.path.exists(f"{out}/{f}"):
            os.remove(f"{out}/{f}")
    p = dsv(rom)[0]
    if os.path.exists(p) and not retoma:
        os.remove(p)
    provado = prova(Gym(rom))
    for args in (["--fase1", rom, estado, out], ["--fase1", rom, estado, out], ["--fase2", rom, out]):
        if args[0] == "--fase1" and os.path.exists(f"{out}/fase1.json"):
            continue                                      # 2a tentativa so se o Cap. 1 nao chegou ao ginasio (robo de batalha)
        r = subprocess.run([sys.executable, os.path.abspath(__file__)] + args, capture_output=True, text=True)
        print("\n".join(l for l in r.stdout.splitlines() if l and not l.startswith(("WIFI", "Slot", "Backup", "CPU", "Savestate", " ", "\t"))))
        if r.returncode:
            print(r.stderr[-2000:])
    R = json.load(open(f"{out}/fase2.json")) if os.path.exists(f"{out}/fase2.json") else {}
    esperado = {"porta_trancada_antes": True, "porta_aberta_depois": True, "ordem_canal1_fechado": True, "c1_fala": True,
                "c1_aberta": True, "c1_ja_aberta_fala": True, "c2_sem_josh_fala": True, "c2_sem_josh_fechada": True,
                "saida_e_volta": True, "volta_c1_aberta": True, "volta_c2_fechada": True, "c2_fala": True, "c2_aberta": True,
                "continue_c2_aberta": True, "continue_c1_aberta": True, "continue_c3_fechada": True,
                "c3_sem_tommy_fala": True, "c3_sem_tommy_fechada": True, "c3_fala": True, "c3_aberta": True,
                "ate_nevard_1": True, "nevard_1_batalha": True, "volta_depois_derrota_tudo_aberto": True,
                "nevard_2_batalha": True, "reentrada": True, "reentrada_tudo_aberto": True, "reentrada_c3_aberta": True}
    esperado.update({k: True for k in ("c1_sem_marc_fala", "c1_sem_marc_fechada", "derrota_marc_ainda_pede", "derrota_marc_canal_fechado",
                                       "reentra_0", "marc_nao_luta_de_novo", "reentra_0_canal1_fechado", "reentra_2", "reentra_2_aberta")})
    falhas = [k for k, v in esperado.items() if R.get(k) != v]
    if not provado: falhas.append("prova_das_3_lutas")
    if R.get("marc") != 1: falhas.append("marc")
    if not (R.get("marc_derrota_acordou") and R["marc_derrota_acordou"][0] == PC_MAPA and R.get("marc_derrota_turnos", -1) > 0):
        falhas.append("derrota_marc")
    if R.get("entrada") and list(R["entrada"]) != [GYM, *ENTRADA]: falhas.append("entrada")   # warp 0 = meio do tapete
    if R.get("josh") != 1: falhas.append("josh")
    if R.get("tommy") != 1: falhas.append("tommy")
    if not R.get("pos_salva") or R.get("continue_pos") != R.get("pos_salva"): falhas.append("continue_pos")
    if not (R.get("depois_da_derrota") and R["depois_da_derrota"][0] != GYM and R.get("derrota_turnos", -1) > 0):
        falhas.append("derrota")
    if not (R.get("depois_vitoria") and R["depois_vitoria"][0] == GYM): falhas.append("vitoria")
    # fala de novo: so a fala 5 (2 paginas, ~4 toques com a escrita); com o TM de novo seriam >= 8 (obteve, guardou, fala 4)
    if not (0 < R.get("fala_de_novo_paginas", 0) <= 4): falhas.append("fala_de_novo_sem_tm")
    pasta = os.environ.get("NEVARD_SAVES_ANTIGOS")
    if pasta:
        import shutil
        for n in "0123n":
            shutil.copy(f"{pasta}/antigo_{n}.dsv", p)
            r = subprocess.run([sys.executable, os.path.abspath(__file__), "--antigo", rom, out, n], capture_output=True, text=True)
            linhas = [l for l in r.stdout.splitlines() if l.startswith(("antigo", "ANTIGO"))]
            print("\n".join(linhas))
            if f"ANTIGO {n} ok" not in linhas:
                falhas.append(f"antigo_{n}"); print(r.stderr[-800:])
        os.remove(p)
    else:
        print("saves antigos: nao testados (defina NEVARD_SAVES_ANTIGOS)")
    for k, v in sorted(R.items()):
        print(f"  {k}: {v}")
    print("falhas:", falhas or "nenhuma")
    print("RESULTADO nevard_ginasio:", "ok" if not falhas else "FALHOU")


if __name__ == "__main__":
    if sys.argv[1] == "--dev-chegar":                     # so desenvolvimento: estado dentro do ginasio
        rom, estado, out, alvo = sys.argv[2:6]; os.makedirs(out, exist_ok=True)
        d = DS(rom); d.load(estado); d.wait(30)
        print(chegar(d, rom, out)); d.save(alvo)
    elif sys.argv[1] == "--grava-antigos":
        grava_antigos(*sys.argv[2:5])
    elif sys.argv[1] == "--antigo":
        antigo(*sys.argv[2:5])
    elif sys.argv[1] == "--fase1":
        fase1(*sys.argv[2:5])
    elif sys.argv[1] == "--dev-fase2b":                   # so desenvolvimento: da comporta 3 aberta em diante
        rom, estado, out = sys.argv[2:5]; R.update(json.load(open(f"{out}/fase2a.json")))
        d = DS(rom); d.load(estado); d.wait(30); fase2b(d, Gym(rom), rom, out)
    elif sys.argv[1] == "--fase2":
        fase2(*sys.argv[2:4])
    else:
        main(*sys.argv[1:4])
