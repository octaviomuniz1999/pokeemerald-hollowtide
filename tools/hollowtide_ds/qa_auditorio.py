#!/usr/bin/env python3
"""Auditorio de Aco, o ginasio do Vessel (29/12; script 0886, 0796, auditorio.json), jogado pelos consoles de verdade.

1. ROM ESTADO_QUARTO PASTA [sala] [treinadores] [derrota] [lados] [vessel] [voo]  (conteudo + provas/visual; a porygon ja vem com o Vessel vencido):
   - sala: entra pela porta de Ferralia (VERSE, Vessel no palco em (6,4)); o guia com a regra; os tres consoles com as
     opcoes todas (a que ja toca, as outras, QUIT e B), o jogador no mesmo tile e virado para o console; em cada faixa so as
     passarelas dela dao passagem (a mesma conta de andaveis() do auditorio.py, tentada com o jogador); o caminho inteiro
     ate o palco sem luta; volta e sai com SOLO ligada: Ferralia devolve a VERSE;
     o seguidor em cada passarela e ilha;
   - treinadores: os quatro lutam ao entrar na visao deles, com o time do 0100;
   - derrota: perde para um da plateia e um do palco; lados: Vessel pelos lados e por tras; voo: Voar ate Ferralia e entrar;
   - vessel: vence no palco (insignia, uma TM91, os dois descem para a plateia, VERSE); perde (acorda no Centro, volta a
     pe, Vessel espera na plateia, em (3,23)), fala, luta de novo e vence ali; continua la depois de sair e voltar.
2. --saves ROM_CONTEUDO PASTA [casos]: SAVE do menu e CONTINUE num emulador novo a cada passo, sem savestate:
   - novos: cada faixa em cada ilha e em cima da passarela, e no palco; reabre no lugar, com a faixa, e um console responde;
   - antigos (AUDITORIO_SAVES_ANTIGOS=pasta do --gera): dentro do ginasio de Goldenrod ou do Auditorio curto -> (6,24), em
     VERSE; no patio -> no lugar, e entra pela porta.
3. --gera ROM_ANTIGA SAVE_BASE PASTA_SAVES [casos]: grava os antigos (curto_* na ROM da copia 30, os outros na de antes de 29/12) (SAVE_BASE: .dsv diante de uma placa ou NPC).
"""
import collections, os, re, shutil, struct, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qa_cap1 import advance, goto, walk
from qa_ferralia_saves import abre, confere, h, injeta, objetos, salva
from qa_save import dsv
from auditorio import ESTADOS, andaveis
import lunia_mundo as L

FERRALIA, GINASIO, CENTRO = 76, 137, 185
PORTA, SAIDA = L.gba("Ferralia", 42, 15), (6, 25)
FAIXAS = ("VERSE", "CHORUS", "SOLO")
CON = {"oeste": (1, 15), "meio": (6, 13), "leste": (11, 11)}
VESSEL = 0
PALCO, PLATEIA = (6, 4), (3, 23)
AO_LADO = (4, 23)                                          # onde o jogador fica depois de vencer no palco
TREINADORES = {(0, 4), (12, 4), (0, 22), (12, 22)}
VISTOS = {(0, 5), (12, 5), (1, 22), (11, 22)}              # a visao de cada um
GUIA = (9, 23)
CHORUS, SOLO, DOWN, VENCEU, CARGO = ("FLAG_HT_AUDITORIUM_CHORUS", "FLAG_HT_AUDITORIUM_SOLO", "FLAG_HT_VESSEL_DOWN",
                                     "FLAG_HT_DEFEATED_VESSEL", "FLAG_HT_FERRALIA_CARGO_DONE")
MARCAS = {"VERSE": (), "CHORUS": (CHORUS,), "SOLO": (SOLO,)}


def anda(d, alvo, faixa, evita=VISTOS):
    """Anda ate alvo so por tiles da faixa (auditorio.py), longe da visao dos treinadores. False se nao ha caminho ou se parou."""
    livres = (andaveis(ESTADOS[FAIXAS.index(faixa)]) | {SAIDA}) - set(evita) - TREINADORES - {GUIA, objetos(d).get(VESSEL)}
    for _ in range(80):
        de = d.where()[1:]
        if de == alvo:
            return True
        ant, q = {alvo: None}, collections.deque([alvo])
        while q and de not in ant:
            c = q.popleft()
            for dx, dz in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                n = (c[0] + dx, c[1] + dz)
                if (n in livres or n == de) and n not in ant:
                    ant[n] = c; q.append(n)
        if de not in ant:
            return False
        n = ant[de]
        walk(d, [{(0, 1): "DOWN", (0, -1): "UP", (1, 0): "RIGHT", (-1, 0): "LEFT"}[(n[0] - de[0], n[1] - de[1])]])
    return False


def menu_aberto(d):
    """O menu de 4 opcoes na tela de baixo: a beirada clara dos quatro botoes, e nao o painel verde do campo."""
    im = d.emu.screenshot()
    return not d.top_is_field() and all(min(im.getpixel((200, y))[:3]) > 130 for y in (212, 260, 308, 356))


def abre_console(d):
    d.press("A", 4, 30)
    for _ in range(40):
        if menu_aberto(d):
            d.wait(20); return True
        d.wait(10)
    return False


def caixa(d):
    return d.emu.screenshot().crop(d.BOX).tobytes()


def recebe(d, pergunta):
    """Depois da escolha: a pergunta do console (ainda na tela) nao conta; espera o escurecimento e a fala, fecha com A e devolve quantas paginas houve."""
    n, ultimo, calmo = 0, pergunta, 0
    for _ in range(120):
        im = d.emu.screenshot()
        if d.box_visible(im):
            calmo = 0
            iguais = 0                                     # texto parado = 3 amostras iguais (pausas entre as letras)
            for _ in range(60):
                d.wait(8); im2 = d.emu.screenshot()
                iguais = iguais + 1 if im2.crop(d.BOX).tobytes() == im.crop(d.BOX).tobytes() else 0; im = im2
                if iguais >= 3:
                    break
            c = im.crop(d.BOX).tobytes()
            if not d.box_visible(im):                      # sumiu durante a espera (o escurecimento)
                continue
            if c != ultimo:
                n += 1; ultimo = c
                recebe.im = im
            if n:
                d.press("A", 4, 30)
            else:
                d.wait(10)
            continue
        calmo = calmo + 1 if d.top_is_field() and n else 0
        if calmo > 6:
            break
        d.wait(10)
    return n


def sala(s, rom):
    d = s.d
    faixa = lambda: next((f for f, m in MARCAS.items() if m and s.flag(m[0])), "VERSE") if not (s.flag(CHORUS) and s.flag(SOLO)) else "DUAS"

    def console(onde, opcao, agora, nome):
        """opcao: uma faixa, QUIT ou B. Confere o tile, o lado (o A seguinte reabre o console sem virar) e as marcas."""
        ok = anda(d, CON[onde], agora); d.press("UP", 4, 20); antes = d.where()
        ok &= abre_console(d); s.foto(nome + "_menu"); perg = caixa(d); n = 0
        if opcao == "B":
            d.press("B", 4, 60)
        else:
            for _ in range(("VERSE", "CHORUS", "SOLO", "QUIT").index(opcao)):
                d.press("DOWN", 4, 12)
            d.press("A", 4, 30)
        if opcao in FAIXAS:
            n = recebe(d, perg); recebe.im.crop((0, 0, 256, 192)).save(f"{s.pasta}/{nome}.png")
        d.wait(60)
        quer, pag = (opcao, 1) if opcao in FAIXAS else (agora, 0)
        fechou = d.top_is_field() and not d.box_visible(); w = d.where(); f = faixa()
        lado = abre_console(d); d.press("B", 4, 60)        # sem apertar direcao: so abre se ficou virado para o console
        s.confere(nome, ok and n == pag and fechou and w == antes and f == quer and lado and not d.box_visible(),
                  f"paginas={n}/{pag} faixa={f} fechou={fechou} lado={lado}")
        return quer

    def passagens(agora, nome, pontas):
        """De cada ponta (tile, lado) tenta pisar na passarela: so a da faixa deixa. Volta ao tile."""
        volta = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}; ruim = []
        livres = andaveis(ESTADOS[FAIXAS.index(agora)])
        for t, lado in pontas:
            dx, dz = {"UP": (0, -1), "DOWN": (0, 1), "LEFT": (-1, 0), "RIGHT": (1, 0)}[lado]
            if not anda(d, t, agora):
                ruim.append((t, "nao chegou")); continue
            for _ in range(2):                             # o 1o aperto numa direcao nova pode so virar
                if d.where()[1:] == t:
                    walk(d, [lado]); d.wait(20)
            pisou = d.where()[1:] == (t[0] + dx, t[1] + dz)
            if pisou != ((t[0] + dx, t[1] + dz) in livres):
                ruim.append((t, lado, d.where()))
            if pisou:
                anda(d, t, agora)
        s.confere(f"passagens {nome}", not ruim, ruim)

    BAIXO = [((x, 20), "UP") for x in (2, 3, 5, 6, 9, 10)]
    OESTE = [((2, 17), "DOWN"), ((3, 17), "DOWN"), ((3, 15), "RIGHT"), ((3, 14), "RIGHT")]
    MEIO = [((5, 14), "LEFT"), ((5, 15), "LEFT"), ((5, 15), "DOWN"), ((6, 15), "DOWN"), ((7, 13), "RIGHT"), ((7, 12), "RIGHT")]
    LESTE = [((9, 12), "LEFT"), ((9, 13), "LEFT"), ((9, 13), "DOWN"), ((10, 13), "DOWN"), ((10, 10), "UP"), ((9, 10), "UP")]

    def seguidor(onde, t, agora):
        """Anda ate t e confere o seguidor no tile de onde o jogador veio, em chao da faixa."""
        ok = anda(d, t, agora); d.wait(30); w = d.where()[1:]; q = objetos(d).get(253); s.foto("seguidor_" + onde.replace(" ", "_"))
        s.confere(f"seguidor {onde}", ok and q and abs(q[0] - w[0]) + abs(q[1] - w[1]) == 1 and q in andaveis(ESTADOS[FAIXAS.index(agora)]), (w, q))
    s.ir(FERRALIA, *PORTA, cod=h(30, s.num[CARGO]), lado=0)
    walk(d, ["UP"] * 3); d.wait(240); s.foto("01_porta"); w, o = d.where(), objetos(d)
    s.confere("entra pela porta: VERSE, Vessel no palco", w[0] == GINASIO and faixa() == "VERSE" and o.get(VESSEL) == PALCO, (w, faixa(), o))
    s.confere("chega ao guia", anda(d, (9, 24), "VERSE")); n = s.falar("UP", "02_guia"); s.confere("guia com a regra", n == 9, f"paginas={n}")
    f = "VERSE"
    passagens(f, "plateia VERSE", BAIXO)
    seguidor("passarela verde", (2, 18), f)
    s.confere("sobe na ilha oeste", anda(d, CON["oeste"], f)); passagens(f, "oeste VERSE", OESTE)
    f = console("oeste", "VERSE", f, "03_oeste_ja_toca")
    f = console("oeste", "QUIT", f, "04_oeste_quit"); f = console("oeste", "B", f, "05_oeste_B")
    f = console("oeste", "SOLO", f, "06_oeste_solo"); passagens(f, "oeste SOLO", OESTE)     # escolha errada: ilha isolada
    f = console("oeste", "VERSE", f, "07_oeste_verse")
    f = console("oeste", "CHORUS", f, "08_oeste_chorus"); passagens(f, "oeste CHORUS", OESTE)
    seguidor("passarela azul da plateia", (5, 18), f); seguidor("entre as ilhas, azul", (4, 14), f); seguidor("ilha do meio", (7, 14), f)
    s.confere("passa para a ilha do meio", anda(d, CON["meio"], f)); passagens(f, "meio CHORUS", MEIO); s.foto("09_ilha_meio")
    f = console("meio", "CHORUS", f, "10_meio_ja_toca")
    f = console("meio", "VERSE", f, "11_meio_verse"); passagens(f, "meio VERSE", MEIO)      # escolha errada
    f = console("meio", "CHORUS", f, "12_meio_chorus"); f = console("meio", "QUIT", f, "13_meio_quit")
    f = console("meio", "SOLO", f, "14_meio_solo"); passagens(f, "meio SOLO", MEIO)
    seguidor("entre as ilhas, vermelha", (8, 12), f); seguidor("passarela vermelha", (10, 16), f); seguidor("ilha leste", (11, 12), f)
    s.confere("passa para a ilha leste", anda(d, CON["leste"], f)); passagens(f, "leste SOLO", LESTE); s.foto("15_ilha_leste")
    f = console("leste", "SOLO", f, "16_leste_ja_toca")
    f = console("leste", "CHORUS", f, "17_leste_chorus"); passagens(f, "leste CHORUS", LESTE)  # escolha errada
    f = console("leste", "QUIT", f, "18_leste_quit")
    f = console("leste", "VERSE", f, "19_leste_verse"); passagens(f, "leste VERSE", LESTE)
    seguidor("passarela do palco", (9, 8), f)
    s.confere("chega ao palco", anda(d, (6, 5), f)); s.foto("20_palco"); o, w = objetos(d), d.where(); q = o.get(253)
    s.confere("seguidor junto", q and abs(q[0] - w[1]) + abs(q[1] - w[2]) == 1, q)
    anda(d, (7, 4), f); s.foto("21_ao_lado_do_vessel")
    s.confere("nenhuma luta no caminho", all(not s.fl(1360 + t) for t in (410, 510, 467, 499)))
    # volta com SOLO e sai: Ferralia devolve a faixa VERSE
    f = console("leste", "SOLO", f, "22_volta_solo"); s.confere("volta a plateia", anda(d, (6, 24), f)); passagens(f, "plateia SOLO", BAIXO)
    anda(d, SAIDA, f); walk(d, ["DOWN"]); d.wait(240); w = d.where()
    s.confere("sai e apaga a faixa", w == (FERRALIA, *PORTA) or (w[0] == FERRALIA and faixa() == "VERSE"), (w, faixa()))
    s.confere("faixa VERSE em Ferralia", faixa() == "VERSE", faixa())
    walk(d, ["UP"] * 3); d.wait(240); s.foto("23_entra_de_novo"); s.confere("entra de novo: VERSE", d.where()[0] == GINASIO and faixa() == "VERSE", (d.where(), faixa()))
    passagens("VERSE", "de novo", BAIXO)


# treinador: (de onde, passo que entra na visao dele)
VISAO = ((410, (1, 5), "LEFT"), (510, (11, 5), "RIGHT"), (467, (2, 22), "LEFT"), (499, (10, 22), "RIGHT"))


def treinadores(s, rom):
    from qa_teatro import luta_do_slot
    d = s.d
    for slot, de, passo in VISAO:
        s.ir(GINASIO, *de, lado=0); quieto = d.top_is_field() and not d.box_visible()
        s.foto(f"treinador_{slot}_antes")                  # ja na tela, antes de enxergar o jogador
        walk(d, [passo])
        for _ in range(40):
            if d.box_visible() or not d.top_is_field():
                break
            d.wait(15)
        s.foto(f"treinador_{slot}"); n = s.falas(f"treinador_{slot}")
        ok, txt = luta_do_slot(s, slot)
        s.confere(f"treinador {slot} luta pela visao", quieto and n and ok, f"paginas={n} {txt}")


def volta_a_pe(s, rom):
    """Do Centro de Ferralia ate dentro do ginasio."""
    from ferralia_cidade import PESSOAS
    d = s.d
    s.ate_parar("DOWN", 14, FERRALIA); d.wait(240)
    goto(d, rom, PORTA, L.CELLS, (FERRALIA,), s.pasta, "volta", fight_ok=False, avoid=[L.gba("Ferralia", *p) for p, _ in PESSOAS.values()])
    walk(d, ["UP"] * 3); d.wait(240)
    return d.where()


def derrota(s, rom):
    """Perde para um treinador da plateia e um do palco: acorda no Centro, volta a pe, VERSE, Vessel no palco, e ele luta de novo."""
    from qa_ferralia_vida import perde
    d = s.d
    for (slot, de, passo), faixa in ((VISAO[2], "SOLO"), (VISAO[0], "VERSE")):
        s.ir(GINASIO, *de, cod=h(30, s.num[CARGO]) + b"".join(h(30, s.num[m]) for m in MARCAS[faixa]) + h(176, CENTRO, 0, 8, 12, 0), lado=0)
        walk(d, [passo]); houve = perde(s, GINASIO); w = d.where(); s.foto(f"derrota_{slot}_centro")
        s.confere(f"perde para o {slot} e acorda no Centro", houve and w[0] == CENTRO and not s.fl(1360 + slot), w)
        w = volta_a_pe(s, rom); o = objetos(d)
        s.confere(f"{slot}: volta, VERSE, Vessel no palco", w[0] == GINASIO and not s.flag(CHORUS) and not s.flag(SOLO) and o.get(VESSEL) == PALCO, (w, o))
        if slot == 467:
            anda(d, de, "VERSE"); walk(d, [passo]); d.wait(200); n = s.falas("derrota_467_de_novo")
            s.confere("467 luta de novo", n and not d.top_is_field(), f"paginas={n}")


def lados(s, rom):
    """Vessel no palco pelos lados e por tras: vira para o jogador e luta."""
    d = s.d
    for nome, t, lado in (("oeste", (5, 4), "RIGHT"), ("leste", (7, 4), "LEFT"), ("tras", (6, 3), "DOWN")):
        s.ir(GINASIO, 9, 10, lado=0); ok = anda(d, t, "VERSE"); s.foto(f"lado_{nome}")
        n = s.falar(lado, f"lado_{nome}"); s.confere(f"Vessel pelo lado {nome}", ok and n == 4 and not d.top_is_field(), f"paginas={n}")


def voo(s, rom):
    """Voar de verdade para Ferralia com a faixa SOLO ligada; entra no ginasio: VERSE."""
    from qa_voo import voar
    d = s.d
    s.confere("Voar ate Ferralia", voar(s.v, "Ferralia", s.pasta, h(30, s.num[SOLO], 30, s.num[CARGO])), d.where())
    s.confere("Voar apaga a faixa", not s.flag(CHORUS) and not s.flag(SOLO))
    from ferralia_cidade import PESSOAS
    goto(d, rom, PORTA, L.CELLS, (FERRALIA,), s.pasta, "voo", fight_ok=False, avoid=[L.gba("Ferralia", *p) for p, _ in PESSOAS.values()])
    walk(d, ["UP"] * 3); d.wait(240); w = d.where(); s.foto("voo_ginasio")
    s.confere("entra em VERSE depois de Voar", w[0] == GINASIO and objetos(d).get(VESSEL) == PALCO and anda(d, (2, 18), "VERSE"), d.where())


def vessel(s, rom):
    from qa_teatro import Bolsa, luta_do_slot
    from qa_ferralia_vida import perde
    d = s.d; bolsa = Bolsa(d, "ITEM_TM091")

    def premio(nome, onde):
        ok, txt = luta_do_slot(s, 513); s.confere(f"{nome}: time do slot 513", ok, txt)
        n = s.ate_fim(nome, lambda: s.flag(VENCEU) and bolsa.quantas() and d.where()[1:] == onde, calmo_min=20); d.wait(60)
        o, w = objetos(d), d.where(); s.foto(f"{nome}_fim")
        s.confere(f"{nome}: insignia, TM e plateia", n >= 6 and w == (GINASIO, *onde) and o.get(VESSEL) == PLATEIA and bolsa.quantas() == 1
                  and not s.flag(CHORUS) and not s.flag(SOLO), f"paginas={n} {w} vessel={o.get(VESSEL)} TM91={bolsa.quantas()}")
    # 1. vence no palco
    s.ir(GINASIO, 9, 10, lado=0)
    s.confere("Vessel no palco", objetos(d).get(VESSEL) == PALCO and anda(d, (6, 5), "VERSE"), d.where())
    n = s.falar("UP", "30_vessel"); s.confere("Vessel fala e luta", n == 4 and not d.top_is_field(), f"paginas={n}")
    premio("31_vitoria", AO_LADO)
    n = s.falar("LEFT", "32_vessel_depois"); s.confere("fala depois", n == 2 and bolsa.quantas() == 1 and d.top_is_field(), f"paginas={n}")
    anda(d, (9, 24), "VERSE"); n = s.falar("UP", "33_guia_depois"); s.confere("guia depois", n == 1, f"paginas={n}")
    anda(d, SAIDA, "VERSE"); walk(d, ["DOWN"]); d.wait(240); s.confere("sai do ginasio", d.where()[0] == FERRALIA, d.where())
    walk(d, ["UP"] * 3); d.wait(240); s.foto("34_volta"); s.confere("continua na plateia", objetos(d).get(VESSEL) == PLATEIA, objetos(d))
    # 2. perde no palco (antes, pelo Centro: e para la que o jogo leva quem perde)
    s.ir(GINASIO, 9, 10, cod=h(30, s.num[CARGO]) + h(176, CENTRO, 0, 8, 12, 0), lado=0)
    anda(d, (6, 5), "VERSE"); n = s.falar("UP", "40_vessel"); houve = perde(s, GINASIO); w = d.where(); s.foto("41_centro")
    s.confere("perde e acorda no Centro", n == 4 and houve and w[0] == CENTRO and not s.flag(VENCEU), w)
    w = volta_a_pe(s, rom); s.foto("42_vessel_espera")
    s.confere("Vessel espera na plateia", w[0] == GINASIO and objetos(d).get(VESSEL) == PLATEIA, (w, objetos(d)))
    # os outros caminhos continuam livres com ele ali, e nenhum tile em volta esconde o jogador
    for k, t in enumerate(((6, 24), (4, 24), (3, 24), (2, 24), (2, 23), (2, 22), (3, 22), (4, 22), (2, 20), (3, 20))):
        s.confere(f"anda em volta {t}", anda(d, t, "VERSE"), d.where()); s.foto(f"43_volta_{k}")
    anda(d, AO_LADO, "VERSE"); n = s.falar("LEFT", "44_vessel_de_novo"); s.confere("luta de novo", n == 4 and not d.top_is_field(), f"paginas={n}")
    premio("45_vitoria", AO_LADO)


# ---- saves
ANTIGOS = {"dentro_antes": ((GINASIO, 13, 5), (CARGO,), (GINASIO, 6, 24), PALCO),
           "dentro_depois": ((GINASIO, 13, 5), (CARGO, VENCEU), (GINASIO, 6, 24), PLATEIA),
           "fora_antes": ((FERRALIA, *PORTA), (CARGO,), None, PALCO),
           "patio": ((FERRALIA, *L.gba("Ferralia", 63, 40)), (CARGO,), None, PALCO)}
# os do Auditorio curto (29/12 a 30/12, 13 x 10; versoes 5 e 6): de qualquer lugar e faixa -> (6,24) em VERSE. --gera na ROM da copia 30
CURTO = {"porta": (6, 25), "plateia": (1, 25), "oeste": (1, 21), "meio": (5, 21), "leste": (11, 21), "palco": (6, 17)}
ENTRADA = (GINASIO, 6, 24)
ANTIGOS.update({f"curto_{f.lower()}_{i}": ((GINASIO, *t), (CARGO, *MARCAS[f]), ENTRADA, PALCO) for i, t in CURTO.items() for f in FAIXAS})
ANTIGOS["curto_perdeu"] = ((GINASIO, 9, 19), (CARGO, DOWN), ENTRADA, PLATEIA)                    # em cima da passarela do palco
ANTIGOS["curto_venceu"] = ((GINASIO, 6, 24), (CARGO, DOWN, VENCEU), ENTRADA, PLATEIA)
ILHAS = {"oeste": (0, 16), "meio": (7, 14), "leste": (11, 12), "palco": (6, 6), "plateia": (6, 24)}
NOVOS = {f"{f.lower()}_{i}": ((GINASIO, *t), f) for i, t in ILHAS.items() for f in FAIXAS if i != "palco" or f == "VERSE"}
NOVOS.update({f"{f.lower()}_passarela": ((GINASIO, *t), f) for f, t in zip(FAIXAS, ((2, 18), (5, 17), (9, 16)))})


def numeros():
    t = open(os.path.join(os.environ["HG"], "data/scr_seq/include/hollowtide_flags.inc")).read()
    return {k: int(v) for k, v in re.findall(r"\.equ\s+(\w+),\s*(\d+)", t)}


def leva(d, alvo, flags, lado="RIGHT", antes=b""):
    n = numeros(); cod = antes + b"".join(h(30, n[f]) for f in flags)
    injeta(d, h(96) + cod + h(176, alvo[0], 0, alvo[1], alvo[2], 1, 97, 2))   # olha para baixo: o A do abre() nao pega um console
    d.press(lado, 4, 20); d.press("A", 4, 60)
    for _ in range(60):
        d.wait(15)
        if d.where() == alvo:
            break
    d.wait(240); advance(d, 3)
    return d.where()


def faixa_de(d):
    from qa_liga3 import Flags
    f, n = Flags(d), numeros()
    d.press("B", 4, 30); d.wait(30)
    c, s = bool(f(n[CHORUS])), bool(f(n[SOLO]))
    return {(0, 0): "VERSE", (1, 0): "CHORUS", (0, 1): "SOLO"}.get((int(c), int(s)), "DUAS")


def usa(d, onde, opcao, agora):
    """Console sem o Teste (saves): devolve True se a faixa trocou, com o jogador no lugar."""
    if not anda(d, CON[onde], agora):
        return False
    d.press("UP", 4, 20); antes = d.where()
    if not abre_console(d):
        return False
    perg = caixa(d)
    for _ in range(FAIXAS.index(opcao)):
        d.press("DOWN", 4, 12)
    d.press("A", 4, 30); n = recebe(d, perg); d.wait(60)
    return n == 1 and d.where() == antes and faixa_de(d) == opcao


def gera_um(rom, caso, pasta):
    alvo, flags, *_ = ANTIGOS[caso]
    d, w = abre(rom); walk(d, ["RIGHT", "RIGHT"])
    print("base", w, "warp", leva(d, alvo, flags, antes=h(137, 248, 100, 0, 0, 0, 0x800C) if caso.startswith("curto") else b""))   # com um seguidor
    d.shot(f"{pasta}/gera_{caso}.png")
    print("SALVO", d.where()); salva(d, pasta, f"gera_{caso}")


def base(rom, caso, pasta):
    """Um jogo novo salvo ao lado do morador de Dawnmere: a base dos saves novos."""
    from ds_driver import DS
    from ds_intro import new_game
    d = DS(rom); new_game(d)
    walk(d, ["UP", "UP", "LEFT", "LEFT", "LEFT", "UP", "LEFT", "LEFT"]); d.wait(200); advance(d, 45); d.wait(60)
    walk(d, ["DOWN"] * 8); d.wait(200); advance(d, 10)
    walk(d, ["DOWN"] * 14 + ["RIGHT"] * 8)                 # o morador ao lado da placa de Dawnmere (qa_montanha_saves)
    print("FIM", d.where()); salva(d, pasta, "base")


def novo(rom, caso, pasta):
    alvo, f = NOVOS[caso]; ok = []
    d, _ = abre(rom, vira="RIGHT")
    w = leva(d, alvo, (CARGO, *MARCAS[f])); d.shot(f"{pasta}/{caso}_1.png")
    confere(ok, "no lugar, com a faixa", w == alvo and faixa_de(d) == f, w)
    print("FIM", d.where(), f, PALCO, all(ok)); salva(d, pasta, f"{caso}_2")


def antigo(rom, caso, pasta):
    alvo, _, abre_em, onde = ANTIGOS[caso]
    ok, tag = [], f"{pasta}/{caso}"
    d, w = abre(rom, tag); confere(ok, "abre no lugar", w == (abre_em or alvo), w)
    if w and w[0] == FERRALIA:
        if caso == "patio":
            npcs = [L.gba("Ferralia", *p) for p in ((59, 41), (69, 44), (63, 41), (67, 42))]
            goto(d, rom, PORTA, L.CELLS, (FERRALIA,), pasta, "porta", fight_ok=True, avoid=npcs)
        walk(d, ["UP"] * 3); d.wait(240)
    o = objetos(d); d.shot(tag + "_2_sala.png")
    confere(ok, "na sala nova, VERSE", d.where()[0] == GINASIO and faixa_de(d) == "VERSE", d.where())
    confere(ok, "Vessel", o.get(VESSEL) == onde, o.get(VESSEL))
    confere(ok, "console oeste: CHORUS", usa(d, "oeste", "CHORUS", "VERSE"), d.where())
    confere(ok, "passa para o meio", anda(d, CON["meio"], "CHORUS"), d.where())
    from qa_divisas import BOLSA
    from qa_teatro import menu
    confere(ok, "mochila", menu(d, BOLSA, tag + "_3_mochila") and faixa_de(d) == "CHORUS", d.where())
    w = d.where(); s = objetos(d).get(253); confere(ok, "seguidor", s and abs(s[0] - w[1]) + abs(s[1] - w[2]) <= 2, s)
    anda(d, (7, 14), "CHORUS")                             # longe do console: o A do abre() trocaria a faixa
    print("FIM", d.where(), "CHORUS", onde, all(ok)); salva(d, pasta, f"{caso}_4")


def reabre(rom, caso, pasta, f, onde):
    ok = []; d, w = abre(rom, f"{pasta}/{caso}_5"); print("REABRE", w); o = objetos(d)
    confere(ok, "faixa", faixa_de(d) == f, faixa_de(d)); confere(ok, "Vessel", o.get(VESSEL) == eval(onde), o.get(VESSEL))
    perto = next((i for i in CON if anda(d, CON[i], f)), None); outra = FAIXAS[(FAIXAS.index(f) + 1) % 3]
    confere(ok, f"console {perto}: {outra}", perto and usa(d, perto, outra, f), d.where()); d.shot(f"{pasta}/{caso}_6.png")
    print("TUDO", all(ok)); d.emu.close()


def roda(modo, *a):
    r = subprocess.run([sys.executable, os.path.abspath(__file__), modo, *a], capture_output=True, text=True)
    t = "\n".join(x for x in (r.stdout + r.stderr).splitlines()
                  if x.startswith(("base", "SALVO", "salvou", "  ", "FIM", "REABRE", "TUDO", "Trace")) or "Error" in x)
    print(t, flush=True)
    return t


def gera(rom, origem, pasta, so=()):
    os.makedirs(pasta, exist_ok=True); p = dsv(rom)[0]; os.makedirs(os.path.dirname(p), exist_ok=True)
    for caso in so or ANTIGOS:
        shutil.copy(origem, p); print("==", caso); roda("--gera_um", rom, caso, pasta); shutil.copy(p, f"{pasta}/{caso}.dsv")


def saves(rom, pasta, so=()):
    os.makedirs(pasta, exist_ok=True); p = dsv(rom)[0]; os.makedirs(os.path.dirname(p), exist_ok=True)
    velhos, tudo = os.environ.get("AUDITORIO_SAVES_ANTIGOS"), True
    if not velhos:
        print("aviso: saves antigos nao testados (defina AUDITORIO_SAVES_ANTIGOS com os .dsv do --gera)")
    casos = so or [*NOVOS, *(ANTIGOS if velhos else ())]
    faltam = [c for c in casos if c in ANTIGOS and not os.path.exists(f"{velhos}/{c}.dsv")]
    if faltam:
        print("FALHOU: save antigo que falta:", *faltam); tudo = False
    casos = [c for c in casos if c not in faltam]; inicio = f"{pasta}/base.dsv"
    if any(c in NOVOS for c in casos) and not os.path.exists(inicio):
        if os.path.exists(p):
            os.remove(p)
        print("== base"); roda("--base", rom, "base", pasta); shutil.copy(p, inicio)
    for caso in casos:
        print("==", caso)
        shutil.copy(inicio if caso in NOVOS else f"{velhos}/{caso}.dsv", p)
        a = roda("--novo" if caso in NOVOS else "--antigo", rom, caso, pasta)
        fim = re.search(r"^FIM (\(.*?\)) (\w+) (\(.*?\)) True$", a, re.M)
        b = roda("--reabre", rom, caso, pasta, fim[2], fim[3]) if fim else ""
        ok = bool(fim and f"REABRE {fim[1]}" in b and "TUDO True" in b)
        tudo &= ok; print(f"{caso}: {'ok' if ok else 'FALHOU'}", flush=True)
    print("RESULTADO qa_auditorio (saves):", "ok" if tudo else "FALHOU")
    return tudo


def jogo(rom, estado, pasta, *partes):
    from qa_storm2 import Teste, Visita
    os.makedirs(pasta, exist_ok=True); s = Teste(Visita(rom, estado, pasta), pasta, rom)
    for f in (sala, treinadores, derrota, lados, vessel, voo):
        if not partes or f.__name__ in partes:
            f(s, rom)
    print(f"RESULTADO qa_auditorio {' '.join(partes)}:", "ok" if s.ok else "FALHOU")
    return s.ok


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "--gera":
        gera(*a[1:4], a[4:])
    elif a[0] == "--saves":
        sys.exit(0 if saves(a[1], a[2], a[3:]) else 1)
    elif a[0].startswith("--"):
        {"--gera_um": gera_um, "--antigo": antigo, "--novo": novo, "--reabre": reabre, "--base": base}[a[0]](*a[1:])
    else:
        if "FAKETIME" not in os.environ and shutil.which("faketime"):
            os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
        sys.exit(0 if jogo(*a) else 1)
