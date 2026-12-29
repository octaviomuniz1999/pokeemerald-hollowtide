#!/usr/bin/env python3
"""Teatro dos Ecos, o ginasio do Jay (28/12; script 0913, 0795-teatro-eventos, teatro.json), jogado pelas mesas de luz.

1. ROM ESTADO_QUARTO PASTA [desafio] [jay]  (conteudo + provas/visual + provas/porygon; o warp do PC so leva ate a porta do Teatro):
   - entra pela porta de Breezeport: Jay escondido, Linh (3,13) e Yumi (11,13) no lugar;
   - cartaz: 4 paginas na janela de placa;
   - erros: mesa A e mesa B com tudo apagado; mesa B com a C acesa (apaga tudo). Depois de cada erro da para tentar na hora.
     A mesa C nao tem erro possivel: e a 1a da ordem. Mesa ja acesa: so a fala, nada muda;
   - sai e volta com a C e a A acesas: continuam; o seguidor continua junto;
   - fileira de tras das mesas fechada; os vaos (5, 8, 11 e 12) livres, com o seguidor, e se sai deles;
   - Linh e Yumi: so lutam quando o jogador fala, e uma vez;
   - 3o acerto: cortina aberta, Jay no palco, a fala e a luta com o slot 484 (o time do 0100 na memoria da batalha);
   - derrota: acorda no Centro, volta andando, as 3 acesas e o Jay no palco; a frente de cada mesa e o vao (8,9) chamam o
     Jay para lutar de novo;
   - vitoria: Jay em (5,11), insignia, TM65 uma vez, flag; fala com ele; sai e volta: continua la.
2. --saves ROM_CONTEUDO PASTA: SAVE do menu e CONTINUE num emulador novo a cada passo, sem savestate:
   - novos: salvo com a mesa C acesa (continua acesa, sem Jay, e a mesa A acende a 2a);
   - antigos (TEATRO_SAVES_ANTIGOS=pasta do --gera): dentro do ginasio antigo, antes e depois de vencer o Jay -> entrada do
     teatro; em Breezeport, antes e depois -> no lugar, e entra pela porta. Jay escondido antes e em (5,11) depois; a mochila abre e
     fecha na sala.
3. --gera ROM_ANTIGA SAVE_BASE PASTA_SAVES: grava os antigos (SAVE_BASE: .dsv diante de uma placa ou NPC).
"""
import os, re, shutil, struct, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qa_cap1 import advance, goto, walk
from qa_ferralia_saves import abre, confere, h, objetos, salva
from qa_save import dsv

BREEZEPORT, TEATRO, CENTRO = 77, 138, 226
PORTA, ENTRADA = (144, 204), (7, 16)                       # em frente a porta, em Breezeport; o tile de dentro
JAY, LINH, YUMI = 0, 1, 3                                  # ids dos bonecos
MESA = {"A": (4, 11), "B": (6, 11), "C": (10, 11)}
PLATEIA, PALCO = (5, 11), (8, 7)
VAO = (8, 9)                                               # entre as mesas B e C, na frente do Jay no palco
FECHADOS = {(x, 9) for x in (3, 4, 6, 7, 9, 10)}           # atras das mesas (28/12): so se via o bone do jogador


def andar_ate(d, alvo):
    """Anda pela sala por caminho livre (mesas, cartaz e bonecos fora), passo a passo."""
    import collections
    presos = {(3, 10), (4, 10), (6, 10), (7, 10), (9, 10), (10, 10), (9, 15)} | {p for i, p in objetos(d).items() if i in (JAY, LINH, YUMI)}
    livres = {(x, z) for x in range(3, 13) for z in range(9, 17)} - presos - FECHADOS | {(7, 17)}
    for _ in range(80):
        de = d.where()[1:]
        if de == alvo:
            return True
        ant, q = {alvo: None}, collections.deque([alvo])
        while q and de not in ant:
            c = q.popleft()
            for dx, dz in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                n = (c[0] + dx, c[1] + dz)
                if n in livres and n not in ant:
                    ant[n] = c; q.append(n)
        if de not in ant:
            return False
        n = ant[de]
        walk(d, [{(0, 1): "DOWN", (0, -1): "UP", (1, 0): "RIGHT", (-1, 0): "LEFT"}[(n[0] - de[0], n[1] - de[1])]])
    return False


def menu(d, ponto, tag):
    """Abre uma tela do menu (sai do campo) e volta: True se abriu, voltou e o jogador esta no mesmo lugar."""
    antes = d.where(); d.touch(*ponto, 8, 200)
    if d.top_is_field():                                   # o 1o toque pode so escolher o botao
        d.press("X", 4, 60); d.press("A", 4, 200)
    abriu = not d.top_is_field(); d.shot(tag + "_telas.png")
    for _ in range(12):
        if d.top_is_field():
            break
        d.press("B", 4, 60)
    d.wait(120)
    for _ in range(2):                                     # o cursor volta no botao do menu: B sai dele (um A reabriria a tela)
        d.press("B", 4, 60)
    return abriu and d.top_is_field() and d.where() == antes


class Bolsa:
    """Quantas TM (a do item dado) ha na mochila: o BAG_DATA vem do r0 das funcoes da bolsa (zera se nenhuma rodou ainda)."""
    def __init__(self, d, item="ITEM_TM065"):
        self.d, self.p = d, 0
        txt = open(os.path.join(os.environ["HG"], "include/constants/item.h")).read()
        self.tm = int(re.search(rf"#define {item}\s+(\w+)", txt)[1], 0)
        for a in (0x02078240, 0x02078340, 0x02078398):     # Bag_GetItemPocket, Bag_GetItemSlotForAdd, Bag_AddItem
            d.emu.memory.register_exec(a, self._hook)

    def _hook(self, addr, size):
        self.p = self.d.emu.memory.register_arm9.r0

    def quantas(self):
        if not self.p:
            return 0
        return sum(q for i, q in struct.iter_unpack("<HH", bytes(self.d.emu.memory.unsigned[self.p:self.p + 0x988])) if i == self.tm)


def jay_some(o):
    return o.get(JAY, (0, 0)) == (0, 0)


def time_por_especie(slot):
    """[(especie, nivel)] do slot no 0100-trainers.patch."""
    hg = os.environ["HG"]; aqui = os.path.dirname(os.path.abspath(__file__))
    num = {k: int(v) for k, v in re.findall(r"#define\s+(SPECIES_\w+)\s+(\d+)", open(os.path.join(hg, "include/constants/species.h")).read())}
    p = open(os.path.join(aqui, "../../hollowtide_ds/patches/content/0100-trainers.patch"), encoding="utf-8").read()
    p = p[p.index(f"\n+    [{slot}] = {{") + 1:]
    linhas = [p.split("\n")[0]]
    for l in p.split("\n")[1:]:
        if l[1:].startswith("    [") or l.startswith("@@"):
            break
        if not l.startswith("-"):
            linhas.append(l[1:])
    b = "\n".join(linhas)
    return list(zip((num[x] for x in re.findall(r"\.species = (SPECIES_\w+)", b)), map(int, re.findall(r"\.level = (\d+)", b))))


def luta_do_slot(s, slot):
    """Vence a luta em curso; confere o time do slot (especie e nivel do 0100) e a marca de treinador vencido."""
    time = time_por_especie(slot); pad = {}

    def alvo(r):
        for sp, lv in time:
            i = r.find(struct.pack("<H", sp))
            while i >= 0:
                if i % 4 == 0 and r[i + 0x34] == lv:
                    hp, mx = struct.unpack_from("<iI", r, i + 0x4C)
                    mv = struct.unpack_from("<4H", r, i + 0x0C)
                    if 0 < mx < 1000 and 0 <= hp <= mx and mv[0] and all(m < 1000 for m in mv):
                        yield i, (sp, lv)
                i = r.find(struct.pack("<H", sp), i + 1)
    houve, achados = s.luta(alvo)
    return houve and time and achados == set(time) and s.fl(1360 + slot), f"achados={sorted(achados)} time={time}"


def jogo(rom, estado, pasta, *partes):
    from qa_storm2 import Teste, Visita, placa_visivel
    from qa_ferralia_vida import perde
    import lunia_mundo as L
    os.makedirs(pasta, exist_ok=True)
    s = Teste(Visita(rom, estado, pasta), pasta, rom); d = s.d; bolsa = Bolsa(d)
    marcas = lambda: "".join(str(int(bool(s.flag(f"FLAG_HT_THEATRE_{k}")))) for k in (1, 2, 3))

    def mesa(k, nome, quer, paginas, recarrega):
        ok = andar_ate(d, MESA[k])
        d.press("UP", 4, 20); d.press("A", 4, 40)
        if recarrega:                                      # a tela escurece antes (acerto) ou no meio (erro) das falas
            n, _ = s.ler(nome, paginas)
        else:
            n = s.falas(nome)
        d.wait(90); w = d.where()
        s.confere(nome, ok and n == paginas and marcas() == quer and w[1:] == MESA[k] and not d.box_visible(),
                  f"paginas={n}/{paginas} marcas={marcas()}")

    luta = lambda slot: luta_do_slot(s, slot)

    def entra(nome):
        walk(d, ["UP"]); d.wait(240); s.foto(nome)
        return d.where()

    def sai():
        andar_ate(d, (7, 17)); walk(d, ["DOWN"]); d.wait(240)
        return d.where()

    # 1. pela porta (antes, pelo Centro: e para la que o jogo leva quem perde)
    def comeca(nome, *luzes):
        fl = ("FLAG_HT_BREEZEPORT_STARTED", "FLAG_HT_BREEZEPORT_LIGHTS", *luzes)
        s.ir(BREEZEPORT, *PORTA, cod=b"".join(h(30, s.num[f]) for f in fl) + h(176, CENTRO, 0, 8, 12, 0), lado=0)
        w = entra(nome); o = objetos(d)
        s.confere("entra pela porta", w[0] == TEATRO and marcas() == "11000"[2 - len(luzes):][:3], (w, marcas()))
        s.confere("Jay escondido, Linh e Yumi", jay_some(o) and o.get(LINH) == (3, 13) and o.get(YUMI) == (11, 13), o)

    if not partes or "desafio" in partes:
        comeca("01_entrada")
        # 2. cartaz
        andar_ate(d, (9, 16)); d.press("UP", 4, 20); d.press("A", 4, 60); janela, vistas = placa_visivel(d), []
        for k in range(4):
            d.wait(200); im = d.emu.screenshot().crop((10, 150, 236, 186)).tobytes()
            if placa_visivel(d) and im not in vistas:
                vistas.append(im); s.foto(f"02_cartaz_p{k + 1}")
            d.press("A", 4, 30)
        for _ in range(3):                                     # a ultima pagina espera um A
            d.wait(60)
            if placa_visivel(d):
                d.press("A", 4, 30)
        s.confere("cartaz na janela de placa", janela and len(vistas) == 4 and not placa_visivel(d), f"{len(vistas)} paginas")
        # 3. erros, acertos e mesa ja acesa
        mesa("A", "03_erro_A", "000", 2, False)
        mesa("B", "04_erro_B", "000", 2, False)
        mesa("C", "05_acerto_C", "100", 2, True)
        mesa("C", "06_C_ja_acesa", "100", 1, False)
        mesa("B", "07_erro_B_com_luz", "000", 2, True)
        mesa("C", "08_de_novo_C", "100", 2, True)
        mesa("A", "09_acerto_A", "110", 1, True)
        mesa("A", "10_A_ja_acesa", "110", 1, False)
        # 4. sair e voltar, mochila, seguidor
        w = sai(); s.confere("sai em frente a porta", w == (BREEZEPORT, *PORTA), w)
        w = entra("11_volta_com_2"); s.confere("volta com 2 acesas", w[0] == TEATRO and marcas() == "110" and jay_some(objetos(d)), marcas())
        walk(d, ["UP", "UP"])                                   # telas do menu: no --saves (neste estado o cartao nao abre em mapa nenhum)
        o = objetos(d); w = d.where(); q = o.get(253)
        s.confere("seguidor junto", q and abs(q[0] - w[1]) + abs(q[1] - w[2]) == 1, q)
        # atras das mesas: dos vaos ninguem entra na fileira de tras, e de cada vao se sai (o seguidor junto)
        for vao, lados in (((5, 9), "LEFT RIGHT"), (VAO, "LEFT RIGHT"), ((11, 9), "LEFT"), ((12, 9), "")):
            chegou = andar_ate(d, vao); d.wait(60); s.foto(f"13_vao_{vao[0]}"); preso = True
            for lado in lados.split():
                walk(d, [lado, lado]); d.wait(30); preso &= d.where()[1:] == vao
            d.press("UP", 4, 20); d.press("A", 4, 60); quieto = d.top_is_field() and not d.box_visible()
            o = objetos(d); q = o.get(253); junto = q and abs(q[0] - vao[0]) + abs(q[1] - vao[1]) == 1 and q not in FECHADOS
            fora = (vao[0], 11); saiu = andar_ate(d, fora)
            s.confere(f"vao {vao}", chegou and preso and quieto and junto and saiu, f"chegou={chegou} fechado={preso} seguidor={q} saiu={saiu}")
        # 5. Linh e Yumi: passar na frente nao comeca a luta
        for nome, slot, lado, onde in (("linh", 486, "LEFT", (4, 13)), ("yumi", 491, "RIGHT", (10, 13))):
            andar_ate(d, onde); d.wait(60); quieto = d.top_is_field() and not d.box_visible()
            n = s.falar(lado, f"14_{nome}"); ok, txt = luta(slot); d.wait(120); advance(d, 3)
            s.confere(f"{nome} luta ao conversar", quieto and n and ok, f"paginas={n} {txt}")
            n = s.falar(lado, f"15_{nome}_depois")
            s.confere(f"{nome} nao luta de novo", n == 1 and d.top_is_field(), f"paginas={n}")
    if not partes or "jay" in partes:
        comeca("16_entrada", "FLAG_HT_THEATRE_1", "FLAG_HT_THEATRE_2")
        # 6. 3o acerto e derrota
        andar_ate(d, (7, 11)); d.press("UP", 4, 20); d.press("A", 4, 40)
        n, u = s.ler("16_terceira", 1); d.wait(150); s.foto("17_cortina_aberta"); o = objetos(d); w = d.where()
        s.confere("cortina abre, Jay no palco", n == 1 and marcas() == "111" and o.get(JAY) == PALCO and w == (TEATRO, 6, 11), (w, o.get(JAY)))
        n = s.falas("18_jay")
        s.confere("Jay fala e a luta comeca", n == 2 and not d.top_is_field(), f"paginas={n}")
        houve = perde(s, TEATRO); w = d.where(); s.foto("19_derrota")
        s.confere("perde e acorda no Centro", houve and w and w[0] == CENTRO and not s.flag("FLAG_HT_DEFEATED_JAY"), w)
        # 7. volta andando
        s.ate_parar("DOWN", 14, BREEZEPORT); d.wait(240)
        from qa_breezeport_portas import NPCS
        goto(d, rom, PORTA, L.CELLS, (BREEZEPORT,), pasta, "volta", fight_ok=False, avoid=NPCS, max_steps=600)
        w = entra("20_volta_depois_da_derrota"); o = objetos(d)
        s.confere("cortina aberta e Jay no palco", w[0] == TEATRO and marcas() == "111" and o.get(JAY) == PALCO, (w, marcas(), o.get(JAY)))
        # a frente das tres mesas e o vao chamam o Jay (cada um a partir do mesmo ponto; a luta segue so a do vao)
        ponto = f"{pasta}/_volta.dst"; d.save(ponto)
        for k in "ABC":
            d.load(ponto); d.wait(30); chegou = andar_ate(d, MESA[k]); n = s.falar("UP", f"21_jay_da_mesa_{k}")
            s.confere(f"mesa {k} chama o Jay", chegou and n == 2 and not d.top_is_field(), f"paginas={n}")
        d.load(ponto); d.wait(30)
        chegou = andar_ate(d, VAO); d.wait(60); s.foto("22_vao_do_palco"); n = s.falar("UP", "23_jay_de_novo")
        s.confere("Jay luta de novo", chegou and n == 2 and not d.top_is_field(), f"paginas={n}")
        ok, txt = luta(484); s.confere("time do slot 484", ok, txt)
        # 8. vitoria
        n = s.ate_fim("24_vitoria", lambda: s.flag("FLAG_HT_DEFEATED_JAY"), calmo_min=20); o = objetos(d); w = d.where()
        s.foto("25_jay_na_plateia")
        s.confere("vence: Jay desce, insignia e TM", n >= 4 and w == (TEATRO, 6, 11) and o.get(JAY) == PLATEIA and bolsa.quantas() == 1,
                  f"paginas={n} {w} jay={o.get(JAY)} TM65={bolsa.quantas()}")
        n = s.falar("LEFT", "26_jay_depois")
        s.confere("fala com o Jay", n == 1 and bolsa.quantas() == 1, f"paginas={n}")
        mesa("A", "27_mesa_depois_da_vitoria", "111", 1, False)
        w = sai(); s.confere("sai de novo", w == (BREEZEPORT, *PORTA), w)
        w = entra("28_volta_vencido"); andar_ate(d, (5, 13)); o = objetos(d); s.foto("29_jay_continua")
        s.confere("Jay continua na plateia", o.get(JAY) == PLATEIA, o.get(JAY))
    print(f"RESULTADO qa_teatro {' '.join(partes)}:", "ok" if s.ok else "FALHOU")
    return s.ok


# ---- saves (SAVE e CONTINUE de verdade; um emulador por passo)
# caso: (warp, flags ligadas antes, onde o CONTINUE abre (None = onde salvou), marcas, o Jay)
ANTIGOS = {"dentro_antes": ((TEATRO, 6, 16), ("LIGHTS",), (TEATRO, *ENTRADA), "000", None),
           "dentro_depois": ((TEATRO, 6, 16), ("LIGHTS", "JAY"), (TEATRO, *ENTRADA), "000", PLATEIA),
           "fora_antes": ((BREEZEPORT, 144, 206), ("LIGHTS",), None, "000", None),
           "fora_depois": ((BREEZEPORT, 144, 206), ("LIGHTS", "JAY"), None, "000", PLATEIA)}
NOVOS = {"novo_meio": ((TEATRO, 10, 11), ("LIGHTS",), None, "100", None),
         "novo_cortina": ((TEATRO, 9, 12), ("LIGHTS", "T1", "T2", "T3"), None, "111", PALCO)}
NOMES = {"LIGHTS": "FLAG_HT_BREEZEPORT_LIGHTS", "JAY": "FLAG_HT_DEFEATED_JAY",
         "T1": "FLAG_HT_THEATRE_1", "T2": "FLAG_HT_THEATRE_2", "T3": "FLAG_HT_THEATRE_3"}


def numeros():
    t = open(os.path.join(os.environ["HG"], "data/scr_seq/include/hollowtide_flags.inc")).read()
    return {k: int(v) for k, v in re.findall(r"\.equ\s+(\w+),\s*(\d+)", t)}


def leva(d, alvo, flags):
    n = numeros(); cod = b"".join(h(30, n[NOMES[f]]) for f in flags)
    from qa_ferralia_saves import injeta
    injeta(d, h(96) + cod + h(176, alvo[0], 0, alvo[1], alvo[2], 0, 97, 2))
    d.press("RIGHT", 4, 20); d.press("A", 4, 60)
    for _ in range(60):
        d.wait(15)
        if d.where() == alvo:
            break
    d.wait(240); advance(d, 3)
    return d.where()


def estado_sala(d):
    from qa_liga3 import Flags
    f, n = Flags(d), numeros(); d.press("A", 4, 30); d.wait(30)
    for _ in range(12):                                    # diante de uma mesa o A abre a fala dela: fecha com B
        if not d.box_visible():
            break
        d.press("B", 4, 40)
    d.wait(30)
    return "".join(str(int(bool(f(n[NOMES[k]])))) for k in ("T1", "T2", "T3")), objetos(d)


def gera_um(rom, caso, pasta):
    alvo, flags, *_ = ANTIGOS[caso]
    d, w = abre(rom); walk(d, ["RIGHT", "RIGHT"])
    print("base", w, "warp", leva(d, alvo, flags)); d.shot(f"{pasta}/gera_{caso}.png")
    print("SALVO", d.where()); salva(d, pasta, f"gera_{caso}")


def confere_sala(ok, d, marcas, jay, nome=""):
    m, o = estado_sala(d)
    confere(ok, f"marcas {nome}", m == marcas and d.top_is_field(), m)
    confere(ok, f"Jay {nome}", jay_some(o) if jay is None else o.get(JAY) == jay, o.get(JAY))
    confere(ok, f"Linh e Yumi {nome}", o.get(LINH) == (3, 13) and o.get(YUMI) == (11, 13), (o.get(LINH), o.get(YUMI)))


def antigo(rom, caso, pasta):
    alvo, _, abre_em, marcas, jay = ANTIGOS[caso]
    ok, tag = [], f"{pasta}/{caso}"
    d, w = abre(rom, tag)
    confere(ok, "abre no lugar", w == (abre_em or alvo), w)
    if w and w[0] == BREEZEPORT:
        walk(d, ["LEFT", "RIGHT", "RIGHT"])                # anda na rua; volta a coluna da porta
        for _ in range(6):
            x = d.where()[1]
            if x == PORTA[0]:
                break
            walk(d, ["LEFT" if x > PORTA[0] else "RIGHT"])
        for _ in range(6):
            if d.where()[0] == TEATRO:
                break
            walk(d, ["UP"]); d.wait(120)
        d.wait(200)
    confere(ok, "no teatro", d.where()[0] == TEATRO, d.where())
    confere_sala(ok, d, marcas, jay); d.shot(tag + "_2_sala.png")
    andar_ate(d, MESA["C"]); d.press("UP", 4, 20); d.press("A", 4, 200); d.wait(120); d.shot(tag + "_3_mesaC.png"); advance(d, 5); d.wait(60)
    m2 = "100" if jay is None else marcas
    confere_sala(ok, d, m2, jay, "(mesa C)")
    from qa_divisas import BOLSA
    confere(ok, "mochila", menu(d, BOLSA, tag + "_3_mochila"), d.where()); confere_sala(ok, d, m2, jay, "(mochila)")
    w = d.where(); s = objetos(d).get(253)
    confere(ok, "seguidor", s and abs(s[0] - w[1]) + abs(s[1] - w[2]) <= 2, s)
    confere(ok, "sem fala aberta", not d.box_visible())
    print("FIM", d.where(), m2, jay, all(ok)); salva(d, pasta, f"{caso}_4")


def novo(rom, caso, pasta):
    from ds_driver import DS
    from ds_intro import new_game
    alvo, flags, _, marcas, jay = NOVOS[caso]
    ok, tag = [], f"{pasta}/{caso}"
    d = DS(rom); new_game(d)
    walk(d, ["UP", "UP", "LEFT", "LEFT", "LEFT", "UP", "LEFT", "LEFT"]); d.wait(200); advance(d, 45); d.wait(60)
    walk(d, ["DOWN"] * 8); d.wait(200); advance(d, 10)
    walk(d, ["DOWN"] * 14 + ["RIGHT"] * 8)                 # o morador ao lado da placa de Dawnmere (qa_montanha_saves)
    leva(d, alvo, flags)
    if caso == "novo_meio":
        d.press("UP", 4, 20); d.press("A", 4, 200); d.wait(120); advance(d, 5); d.wait(60)
    confere_sala(ok, d, marcas, jay); d.shot(tag + "_2_sala.png")
    confere(ok, "sem fala aberta", not d.box_visible())
    print("FIM", d.where(), marcas, jay, all(ok)); salva(d, pasta, f"{caso}_3")


def reabre(rom, caso, pasta, marcas, jay):
    ok = []; jay = eval(jay)
    d, w = abre(rom, f"{pasta}/{caso}_5"); print("REABRE", w)
    confere_sala(ok, d, marcas, jay, "(reaberto)")
    if marcas == "100":                                    # e o desafio continua de onde parou
        andar_ate(d, MESA["A"]); d.press("UP", 4, 20); d.press("A", 4, 200); d.wait(120); advance(d, 4); d.wait(60)
        confere_sala(ok, d, "110", None, "(mesa A)"); d.shot(f"{pasta}/{caso}_6_mesaA.png")
    print("TUDO", all(ok)); d.emu.close()


def roda(modo, *a):
    r = subprocess.run([sys.executable, os.path.abspath(__file__), modo, *a], capture_output=True, text=True)
    t = "\n".join(x for x in (r.stdout + r.stderr).splitlines()
                  if x.startswith(("base", "SALVO", "salvou", "  ", "FIM", "REABRE", "TUDO", "Trace")) or "Error" in x)
    print(t, flush=True)
    return t


def gera(rom, base, pasta):
    os.makedirs(pasta, exist_ok=True); p = dsv(rom)[0]; os.makedirs(os.path.dirname(p), exist_ok=True)
    for caso in ANTIGOS:
        shutil.copy(base, p); print("==", caso); roda("--gera_um", rom, caso, pasta); shutil.copy(p, f"{pasta}/{caso}.dsv")


def saves(rom, pasta, so=()):
    os.makedirs(pasta, exist_ok=True); p = dsv(rom)[0]; os.makedirs(os.path.dirname(p), exist_ok=True)
    velhos, tudo = os.environ.get("TEATRO_SAVES_ANTIGOS"), True
    if not velhos:
        print("aviso: saves antigos nao testados (defina TEATRO_SAVES_ANTIGOS com os .dsv do --gera)")
    for caso in so or [*NOVOS, *(ANTIGOS if velhos else ())]:
        print("==", caso)
        if caso in NOVOS:
            if os.path.exists(p):
                os.remove(p)
            a = roda("--novo", rom, caso, pasta)
        else:
            shutil.copy(f"{velhos}/{caso}.dsv", p); a = roda("--antigo", rom, caso, pasta)
        fim = re.search(r"^FIM (\(.*?\)) (\d+) (.*) True$", a, re.M)
        b = roda("--reabre", rom, caso, pasta, fim[2], fim[3]) if fim else ""
        ok = bool(fim and f"REABRE {fim[1]}" in b and "TUDO True" in b)
        tudo &= ok; print(f"{caso}: {'ok' if ok else 'FALHOU'}", flush=True)
    print("RESULTADO qa_teatro (saves):", "ok" if tudo else "FALHOU")
    return tudo


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "--gera":
        gera(*a[1:4])
    elif a[0] == "--saves":
        sys.exit(0 if saves(a[1], a[2], a[3:]) else 1)
    elif a[0].startswith("--"):
        {"--gera_um": gera_um, "--antigo": antigo, "--novo": novo, "--reabre": reabre}[a[0]](*a[1:])
    else:
        if "FAKETIME" not in os.environ and shutil.which("faketime"):
            os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
        sys.exit(0 if jogo(*a) else 1)
