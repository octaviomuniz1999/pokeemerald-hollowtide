#!/usr/bin/env python3
"""Poke Ball nas lojas (23/12), na ROM de conteudo + provas/visual + provas/porygon (warp pelo PC do quarto).

O InitMartUI do HGSS so poe a Poke Ball (1o item da loja por insignias) na lista com a flag 154 (FLAG_UNK_09A), que o
HGSS ligava no tutorial de captura da Lyra na Route 29; esse script saiu do nosso jogo e a loja ficou sem Poke Ball.
Agora a flag liga no laboratorio (entrega do inicial e da Pokedex, como a FLAG_ADVENTURE_STARTED do GBA) e o script
comum das lojas (std_pokemart / std_special_mart) liga a flag para quem ja tem a Pokedex (saves de antes da correcao).

Nenhuma flag e ligada por fora: o jogo novo vai do quarto ao laboratorio andando; as flags so sao LIDAS da RAM.
Passos:
 1. Jogo novo, antes do laboratorio: warp do PC ate a loja de Harvestvale; a flag 154 desligada; a compra do 1o item
    da lista NAO e Poke Ball (a lista comeca na Potion); a cliente diz que as Poke Balls acabaram.
 2. Anda ate o Prof. Alex, recebe o inicial (a flag 154 liga no laboratorio), volta para o quarto.
 3. Loja de Harvestvale: compra de verdade do 1o item = Poke Ball (o dinheiro cai 200, a Poke Ball da bolsa sobe 1);
    a cliente agora diz que vai comprar Poke Balls; sai da loja, vai ao mato da Route 1 e captura um Pokemon selvagem
    com a Poke Ball (a bolsa perde 1 Poke Ball, o time ganha 1 Pokemon).
 4. Todas as lojas por insignias das cidades da historia: o 1o item comprado e Poke Ball; as lojas especiais
    (inclusive a loja de departamentos) abrem a lista e compram o 1o item.
 5. Save antigo (opcional, LOJA_SAVE_ANTIGO=arquivo .dsv salvo com uma ROM de antes da correcao, depois do Nevard):
    CONTINUE num emulador novo, flag 154 desligada, entra na loja de Harvestvale, compra Poke Ball; a flag liga.
Uso: qa_loja.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, re, shutil, struct, sys
sys.path.insert(0, os.path.dirname(__file__))
from ds_driver import DS
from qa_visual import Visita
from qa_storm2 import Teste
from qa_liga3 import Flags
from qa_cap1 import walk, goto, face, advance, starter_screen
from lunia_mundo import CELLS, D

POKE_BALL, POTION, FLAG_154, FLAG_GOT_POKEDEX = 4, 17, 154, 107
AIR_MAIL, STEEL_MAIL = 146, 142
RAM0 = 0x02000000
BAG_HOOKS = (0x02078240, 0x02078340)         # Bag_GetItemPocket, Bag_GetItemSlotForAdd (hg-engine, r0 = BAG_DATA)
BAG_SIZE = 0x988                             # ate registeredItems (bag.o do hg-engine)
DAWNMERE, ROUTE1, HARVESTVALE, CASA, QUARTO, LAB, MART_HV = 60, 33, 67, 63, 64, 61, 68
NPCS_D = {D(23, 18), D(11, 24), D(27, 10)}
# lojas das cidades da historia: (nome, mapa, x, z, lado do jogador) diante do balcao; tipo pokemart = por insignias.
# As cinco lojas especiais de Harvestvale, T11, T04, T05 e T03 voltaram em 23/12 (antes escondidas pela flag do HGSS e pela
# FLAG_GOT_TRAINER_CARD); o 1o item da lista de cada uma e conferido com a lista oficial do HeartGold (ESPECIAL)
LOJAS = [("harvestvale", 68, 3, 6, 2, "pokemart"), ("harvestvale_especial", 68, 3, 4, 2, "especial"),
         ("brisa", 227, 3, 6, 2, "pokemart"), ("brisa_especial", 227, 3, 4, 2, "especial"),
         ("ferralia_depto_2f", 192, 22, 7, 3, "especial"), ("ferralia_depto_2f_b", 192, 22, 5, 3, "especial"),
         ("ferralia_depto_3f", 193, 22, 7, 3, "especial"), ("ferralia_depto_4f", 194, 22, 7, 3, "especial"),
         ("ferralia_depto_5f", 195, 22, 7, 3, "especial"),
         ("t10r0101", 300, 16, 20, 0, "especial"),
         ("t06", 360, 3, 6, 2, "pokemart"), ("t06_especial", 360, 3, 4, 2, "especial"),
         ("t11", 409, 3, 6, 2, "pokemart"), ("t11_especial", 409, 3, 4, 2, "especial"),
         ("t04", 426, 3, 6, 2, "pokemart"), ("t04_especial", 426, 3, 4, 2, "especial"),
         ("t05", 433, 3, 6, 2, "pokemart"), ("t05_especial", 433, 3, 4, 2, "especial"),
         ("t03", 474, 3, 6, 2, "pokemart"), ("t03_especial", 474, 3, 4, 2, "especial"),
         ("t08", 478, 3, 6, 2, "pokemart"),
         ("t02", 500, 3, 6, 2, "pokemart"), ("t02_especial", 500, 3, 4, 2, "especial")]
# vendedores especiais que voltaram: (1o item, preco) da lista oficial do HeartGold (Air Mail, ou Steel Mail na de Pewter)
ESPECIAL = {**{n: (AIR_MAIL, 50) for n in ("harvestvale_especial", "t11_especial", "t04_especial", "t05_especial")},
            "t03_especial": (STEEL_MAIL, 50)}
CLIENTE = (MART_HV, 7, 5, 0)                 # cliente de Harvestvale (7,4): o jogador abaixo dela, virado para cima


def ram(d):
    return bytes(d.emu.memory.unsigned[RAM0:RAM0 + 0x400000])


def tela_loja(d):
    return d.emu.screenshot().getpixel((250, 380))[:3] == (40, 104, 200)


def aprende_enderecos(antes, depois):
    """1a compra de Poke Ball (5 -> 6 depois do laboratorio, 200 de dinheiro): acha o par (item 4, quantidade) da bolsa
    que subiu 1 e o u32 de dinheiro que caiu exatamente 200, perto um do outro (bolsa e perfil ficam juntos no save).
    Devolve (endereco da Poke Ball na bolsa, endereco do dinheiro) ou (None, None)."""
    ha = struct.unpack(f"<{len(antes) // 2}H", antes); hb = struct.unpack(f"<{len(depois) // 2}H", depois)
    wa = struct.unpack(f"<{len(antes) // 4}I", antes); wb = struct.unpack(f"<{len(depois) // 4}I", depois)
    din = [RAM0 + 4 * k for k, (x, y) in enumerate(zip(wa, wb)) if 200 <= x <= 999999 and x - y == 200]
    bola = [RAM0 + 2 * k for k in range(0, len(ha) - 1, 2)
            if ha[k] == hb[k] == POKE_BALL and 0 < ha[k + 1] < 999 and hb[k + 1] == ha[k + 1] + 1]
    pares = sorted((abs(b - m), b, m) for b in bola for m in din if abs(b - m) < 0x4000)
    return (pares[0][1], pares[0][2]) if pares else (None, None)


class Loja:
    def __init__(self, s, pasta, d=None):
        self.s, self.d, self.pasta = s, d or s.d, pasta
        self.end_bola = self.end_dinheiro = None

    def dinheiro(self, r=None):
        r = r if r is not None else ram(self.d)
        return struct.unpack_from("<I", r, self.end_dinheiro - RAM0)[0]

    def _bolsa(self, r):
        o = self.end_bola - RAM0
        a = o - BAG_SIZE
        return struct.iter_unpack("<HH", r[a:o + BAG_SIZE])

    def qtd(self, item, r=None):
        """Quantidade do item na bolsa (pares item/quantidade alinhados com a Poke Ball, ate um BAG_DATA de cada lado)."""
        r = r if r is not None else ram(self.d)
        return sum(q for i, q in self._bolsa(r) if i == item and q < 1000)

    def itens(self, r):
        return {i for i, q in self._bolsa(r) if 0 < i < 1000 and 0 < q < 1000}

    def foto(self, nome):
        self.d.shot(os.path.join(self.pasta, f"{nome}.png"))

    def compra_primeiro(self, nome):
        """Fala com o balconista em frente, BUY, compra 1 do 1o item da lista. Devolve (abriu, itens que subiram na
        bolsa {item: (antes, depois)}, quedas de dinheiro)."""
        d = self.d
        d.press("A", 4, 30)
        abriu = False
        for k in range(30):
            d.wait(20)
            if tela_loja(d):
                abriu = True
                break
            d.press("A", 4, 10)                          # fala de boas-vindas e o menu BUY / SELL / QUIT (BUY = 1o)
        if not abriu:
            self.foto(f"{nome}_sem_lista"); advance(d, 6); return False, {}, None
        d.wait(60); self.foto(f"{nome}_lista")
        antes = ram(d)
        d.press("A", 4, 80); d.wait(40); self.foto(f"{nome}_item")    # 1o item: "X? Certainly. How many...?"
        for k in range(4):                               # quantidade 1 -> "That'll be ..." YES -> "Here you are." -> fim
            d.press("A", 4, 80); d.wait(40)
            if k == 1:
                self.foto(f"{nome}_preco")
        d.wait(60); self.foto(f"{nome}_comprou")
        depois = ram(d)
        self._fecha()
        if getattr(self, "_bruta", False):
            return True, antes, depois
        if self.end_bola is None:
            self.end_bola, self.end_dinheiro = aprende_enderecos(antes, depois)
        if self.end_bola is None:
            subiu, caiu = {}, None
        else:
            subiu = {i: (self.qtd(i, antes), self.qtd(i, depois)) for i in self.itens(depois)
                     if self.qtd(i, antes) != self.qtd(i, depois)}
            caiu = self.dinheiro(antes) - self.dinheiro(depois)
        return True, subiu, caiu

    def compra_bruta(self, nome):
        """Como compra_primeiro, mas devolve (abriu, RAM antes, RAM depois)."""
        self._bruta = True
        try:
            return self.compra_primeiro(nome)
        finally:
            self._bruta = False

    def _fecha(self):
        d = self.d
        for _ in range(4):                               # fecha a lista e o menu
            d.press("B", 4, 40)
        for _ in range(20):
            d.wait(20)
            if d.top_is_field() and not tela_loja(d) and not d.box_visible():
                break
            d.press("B", 4, 20)
        d.wait(60)

    def fala_cliente(self, nome):
        """A cliente anda de um lado para o outro (x 6-8): aperta A ate ela estar na frente e a fala abrir."""
        d = self.d
        for _ in range(60):
            face(d, "UP"); d.press("A", 4, 30)
            d.wait(20)
            if d.box_visible():
                break
        d.wait(80); self.foto(nome)
        im = d.emu.screenshot().crop(d.BOX)
        advance(d, 6); d.wait(30)
        return im


def menu_batalha(d):
    """Menu de comandos da batalha (FIGHT vermelho, BAG laranja, RUN azul)."""
    im = d.emu.screenshot()
    r, g, b = im.getpixel((60, 270))[:3]
    r2, g2, b2 = im.getpixel((128, 370))[:3]
    return r > 180 and g < 90 and b < 90 and b2 > r2 + 60          # as cores escurecem quando o menu abre e fecha


def captura(d, pasta, tentativas=6):
    """Pela tela da bolsa da batalha: BAG -> POKe BALLS -> 1o item (Poke Ball) -> USE, ate a captura ou o fim da luta.
    Devolve (bolas jogadas, voltou ao campo)."""
    jogadas = 0
    for it in range(600):
        if d.top_is_field() and not d.box_visible():
            return jogadas, True
        if menu_batalha(d) and jogadas < tentativas:
            d.wait(20); d.shot(f"{pasta}/captura_menu_{jogadas}.png")
            d.touch(30, 178, 6, 60); d.touch(192, 48, 6, 60); d.touch(64, 40, 6, 60)
            d.shot(f"{pasta}/captura_bolsa_{jogadas}.png")
            d.touch(100, 172, 6, 60); jogadas += 1
            for _ in range(10):
                d.wait(30)
            d.shot(f"{pasta}/captura_jogou_{jogadas}.png")
            continue
        if menu_batalha(d):                              # acabaram as tentativas: foge
            d.touch(128, 178, 6, 60); continue
        im = d.emu.screenshot()
        if im.getpixel((128, 4))[:3] == (232, 48, 48) and im.getpixel((20, 60))[:3] == (248, 248, 248):
            if jogadas and not os.path.exists(f"{pasta}/captura_pokedex.png"):
                d.shot(f"{pasta}/captura_pokedex.png")
            d.press("A", 4, 40); d.touch(128, 96, 6, 40)   # "Pokedex registration completed": A / toque fecha
            continue
        d.press("B", 4, 30)                              # "Gotcha!", apelido (B = NO)
    return jogadas, False


def sai_e_captura(lj, pasta, ok):
    """Da loja de Harvestvale (diante do balcao) ate o mato da Route 1 e captura com a Poke Ball comprada."""
    d = lj.d
    walk(d, ["RIGHT"])
    walk(d, ["DOWN"] * 6, stop_map=HARVESTVALE); d.wait(200)
    goto(d, ROM[0], (101, 86), CELLS, (HARVESTVALE, ROUTE1), pasta, "mato",
         fight_ok=False)
    w = d.where()
    lj.foto("captura_0_mato")
    antes = ram(d)
    luta = False
    for k in range(300):
        walk(d, ["LEFT" if k % 2 == 0 else "RIGHT"]); d.wait(6)
        if not d.top_is_field():
            luta = True
            break
    jogadas, voltou = captura(d, pasta) if luta else (0, False)
    d.wait(60); lj.foto("captura_9_campo")
    depois = ram(d)
    b0, b1 = lj.qtd(POKE_BALL, antes), lj.qtd(POKE_BALL, depois)
    # time: PARTY {int max = 6; int count; ...} no save, perto do perfil do jogador
    o = lj.end_dinheiro - RAM0
    times = [k for k in range(max(0, o - 0x8000) & ~3, o + 0x8000, 4)
             if struct.unpack_from("<2I", antes, k) in {(6, n) for n in range(1, 6)}
             and struct.unpack_from("<2I", depois, k) == (6, struct.unpack_from("<I", antes, k + 4)[0] + 1)]
    ok["captura"] = (luta and voltou and b1 == b0 - jogadas and jogadas >= 1 and bool(times),
                     f"mato {w}, luta {luta}, bolas jogadas {jogadas}, Poke Ball na bolsa {b0} -> {b1}, "
                     f"time +1 em {[hex(RAM0 + k) for k in times]}")


ROM = [None]


def confere(ok, nome, cond, info):
    ok[nome] = (bool(cond), info)
    print(f"{nome}: {'ok' if cond else 'FALHOU'} - {info}", flush=True)


def ao_lab_e_volta(d, rom, pasta):
    """Do quarto (jogo novo) ate o Prof. Alex e de volta ao PC do quarto, andando (fluxo do qa_cp03d)."""
    walk(d, ["UP", "UP", "LEFT", "LEFT", "LEFT", "UP", "LEFT", "LEFT"]); d.wait(200)
    advance(d, 45); d.wait(60)
    walk(d, ["DOWN"] * 8, stop_map=DAWNMERE); d.wait(200); advance(d, 6)
    goto(d, rom, D(13, 10), CELLS, (DAWNMERE,), pasta, "c", avoid=NPCS_D)
    walk(d, ["UP"] * 4, stop_map=LAB); d.wait(200)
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
    advance(d, 70); d.shot(f"{pasta}/lab_inicial.png")
    walk(d, ["LEFT", "LEFT"] + ["DOWN"] * 9, stop_map=DAWNMERE); d.wait(200); advance(d, 4)
    goto(d, rom, (64, 31), CELLS, (DAWNMERE,), pasta, "c", avoid=NPCS_D)
    walk(d, ["UP"], stop_map=CASA); d.wait(200)
    for _ in range(8):
        walk(d, ["UP"]); d.wait(20)
    walk(d, ["LEFT"]); d.wait(200)
    for k in ["DOWN", "DOWN", "RIGHT", "RIGHT", "RIGHT"]:
        walk(d, [k]); d.wait(20)
    return d.where()


def antigo(rom, pasta):
    """Processo proprio (emulador novo, sem savestate): CONTINUE do save de antes da correcao (LOJA_SAVE_ANTIGO,
    depois do Nevard, flag 154 desligada), anda ate a loja de Harvestvale e compra o 1o item (tem de ser Poke Ball)."""
    from qa_save import DSV_DIR
    ok = {}
    os.makedirs(DSV_DIR, exist_ok=True)
    shutil.copy(os.environ["LOJA_SAVE_ANTIGO"], os.path.join(DSV_DIR, os.path.splitext(os.path.basename(rom))[0] + ".dsv"))
    d = DS(rom)
    fl = Flags(d)
    for i in range(200):
        d.wait(60)
        d.press("START" if i % 2 else "A", 4, 30)
        if i > 10 and d.top_is_field():
            break
    d.wait(200); advance(d, 3)
    d.press("DOWN", 16, 30); d.press("UP", 16, 30)      # o gancho do avatar so dispara quando o jogador anda
    w = d.where(); d.shot(f"{pasta}/antigo_1_continue.png")
    confere(ok, "antigo_continue", w and w[0] == HARVESTVALE, f"CONTINUE em {w}")
    goto(d, rom, (120, 123), CELLS, (HARVESTVALE,), pasta, "antigo")
    f0 = fl(FLAG_154)
    confere(ok, "antigo_flag_desligada", f0 is False and fl(FLAG_GOT_POKEDEX), f"save antigo: flag 154 = {f0}, "
            f"Pokedex = {fl(FLAG_GOT_POKEDEX)}")
    walk(d, ["UP"], stop_map=MART_HV); d.wait(200)
    for _ in range(8):                                   # do tapete da porta ate a frente do balcao (4,6), depois (3,6)
        w = d.where()
        if w and w[2] <= 6:
            break
        walk(d, ["UP"]); d.wait(10)
    walk(d, ["LEFT"]); d.wait(10)
    face(d, "LEFT"); d.wait(20)
    w = d.where(); d.shot(f"{pasta}/antigo_2_balcao.png")
    lj = Loja(None, pasta, d)
    abriu, antes, depois = lj.compra_bruta("antigo_3")
    a, m = aprende_enderecos(antes, depois) if abriu else (None, None)
    confere(ok, "antigo_compra_poke_ball", a is not None, f"balcao {w}: 1o item comprado = Poke Ball "
            f"(bolsa {hex(a or 0)}, dinheiro {hex(m or 0)})")
    confere(ok, "antigo_flag_ligou", fl(FLAG_154), "a loja ligou a flag 154 (Pokedex ja obtida)")
    print(f"RESULTADO qa_loja_antigo: {'ok' if all(v[0] for v in ok.values()) else 'FALHOU'}")


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    ok, ROM[0] = {}, rom
    v = Visita(rom, estado, pasta)                       # PC do quarto, jogo novo (antes do laboratorio)
    s = Teste(v, pasta, rom); d = s.d
    pc_antes = v.pc
    # 2 (primeiro, para achar a bolsa e o dinheiro na RAM): laboratorio andando, volta ao PC
    d.load(estado); d.wait(30)
    w = ao_lab_e_volta(d, rom, pasta)
    confere(ok, "lab", w == (QUARTO, 6, 6) and s.fl(FLAG_154) and s.fl(FLAG_GOT_POKEDEX),
            f"de volta ao quarto {w}; flag 154 = {s.fl(FLAG_154)}, Pokedex = {s.fl(FLAG_GOT_POKEDEX)}")
    d.press("UP", 16, 24); d.press("UP", 4, 20)
    pc_depois = os.path.join(pasta, "_pc_depois_do_lab.dst"); d.save(pc_depois)
    lj = Loja(s, pasta)
    # 3. Harvestvale depois do laboratorio: compra real, cliente, captura
    v.pc = pc_depois
    s.ir(MART_HV, 3, 6, lado=2)
    abriu, subiu, caiu = lj.compra_primeiro("depois_lab_harvestvale")
    confere(ok, "depois_lab_compra", abriu and lj.end_bola and subiu.get(POKE_BALL, (0, 0))[1] == subiu.get(POKE_BALL, (0, 0))[0] + 1
            and caiu == 200, f"lista abriu {abriu}; bolsa {subiu}; dinheiro -{caiu}")
    sai_e_captura(lj, pasta, ok)
    print(f"captura: {'ok' if ok['captura'][0] else 'FALHOU'} - {ok['captura'][1]}", flush=True)
    s.ir(*CLIENTE[:3], lado=CLIENTE[3])
    fala_depois = lj.fala_cliente("cliente_depois_do_lab")
    # 1. antes do laboratorio
    v.pc = pc_antes
    s.ir(MART_HV, 3, 6, lado=2)
    f = s.fl(FLAG_154)
    abriu, subiu, caiu = lj.compra_primeiro("antes_lab_harvestvale")
    confere(ok, "antes_lab_sem_poke_ball", abriu and f is False and POKE_BALL not in subiu and subiu.get(POTION, (0, 0))[1] == 1
            and caiu == 200, f"flag 154 = {f}; lista abriu {abriu}; 1o item comprado {subiu} (17 = Potion); dinheiro -{caiu}")
    confere(ok, "antes_lab_flag_continua", s.fl(FLAG_154) is False, "a loja nao liga a flag sem a Pokedex")
    s.ir(*CLIENTE[:3], lado=CLIENTE[3])
    fala_antes = lj.fala_cliente("cliente_antes_do_lab")
    confere(ok, "cliente", fala_antes.tobytes() != fala_depois.tobytes(), "fala da cliente muda depois do laboratorio "
            "(capturas cliente_antes_do_lab / cliente_depois_do_lab)")
    # 4. lojas das cidades da historia (depois do laboratorio)
    v.pc = pc_depois
    so = os.environ.get("LOJA_SO", "").split(",") if os.environ.get("LOJA_SO") else None
    for nome, mapa, x, z, lado, tipo in LOJAS:
        if so and nome not in so:
            continue
        s.ir(mapa, x, z, lado=lado)
        w = d.where()
        abriu, subiu, caiu = lj.compra_primeiro(f"loja_{nome}")
        if tipo == "pokemart":
            b = subiu.get(POKE_BALL, (0, 0))
            confere(ok, f"loja_{nome}", abriu and b[1] == b[0] + 1 and caiu == 200, f"{w}: 1o item {subiu}, dinheiro -{caiu}")
        elif nome in ESPECIAL:
            item, preco = ESPECIAL[nome]
            q = subiu.get(item, (0, 0))
            confere(ok, f"loja_{nome}", abriu and w and w[0] == mapa and q[1] == q[0] + 1 and caiu == preco,
                    f"{w}: vendedor especial, lista abriu {abriu}, comprou {subiu} (item {item}), dinheiro -{caiu}")
        else:
            confere(ok, f"loja_{nome}", abriu and w and w[0] == mapa, f"{w}: lista abriu {abriu}, comprou {subiu}, "
                    f"dinheiro -{caiu}")
    # 5. save antigo, num processo novo
    if os.environ.get("LOJA_SAVE_ANTIGO"):
        import subprocess
        from qa_save import DSV_DIR
        d.emu.close()
        dsv = os.path.join(DSV_DIR, os.path.splitext(os.path.basename(rom))[0] + ".dsv")
        guardado = dsv + ".qa_loja"
        if os.path.exists(dsv):
            shutil.move(dsv, guardado)
        try:
            r = subprocess.run([sys.executable, __file__, "--antigo", rom, pasta], capture_output=True, text=True)
        finally:                                         # o save antigo nao pode ficar para os outros testes desta ROM
            if os.path.exists(dsv):
                os.remove(dsv)
            if os.path.exists(guardado):
                shutil.move(guardado, dsv)
        linhas = [l for l in r.stdout.splitlines() if l.startswith("antigo_") or l.startswith("RESULTADO")]
        print("\n".join(linhas))
        ok["save_antigo"] = (any(l == "RESULTADO qa_loja_antigo: ok" for l in linhas), "")
    else:
        print("save_antigo: nao testado (defina LOJA_SAVE_ANTIGO com um .dsv salvo depois do Nevard numa ROM de antes "
              "da correcao)")
    falhas = [k for k, (c, _) in ok.items() if not c]
    print(f"RESULTADO qa_loja: {'ok' if not falhas else 'FALHOU ' + ' '.join(falhas)}")
    return not falhas


if __name__ == "__main__":
    if sys.argv[1] == "--antigo":
        antigo(sys.argv[2], sys.argv[3])
    else:
        sys.exit(0 if main(*sys.argv[1:4]) else 1)
