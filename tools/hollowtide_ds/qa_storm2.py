#!/usr/bin/env python3
"""Teste dirigido dos eventos da Storm Mountain (17/12, Cap. 12 etapa 2a), na ROM de conteudo + provas/visual +
provas/porygon (warp pelo PC do quarto; comandos de script escritos na RAM antes do warp, como no qa_liga3).
32 = MAP_R28 (a trilha), 90 = MAP_T31 (a crista e o alto da trilha), 296 = MAP_R26R0101 (a cabana da Joy),
462 = MAP_D41R0105 (a caverna do Steven). Coordenadas do GBA (lunia_mundo.gba) nos mapas externos.

Casos:
- textos no ROM: as falas do GBA nos bancos 371 (trilha), 366 (cabana) e 636 (crista);
- Steven: o gatilho (19-20,38) faz o jogador olhar e o Steven fala (todas as paginas); FLAG_HT_STEVEN_MET liga; o
  gatilho nao repete; falar com ele depois da a outra fala;
- Leon: o gatilho (7-11,20), o grito do Charizard e a fala; FLAG_HT_LEON_MET liga; nao repete; a fala de depois;
  da linha 17 (zona do T31) a copia dele aparece e fala;
- Cynthia, SIM: o gatilho (17-18,14), o aviso, a pergunta; SIM -> o agradecimento e o jogador desce um passo
  (17,15), sem luta e sem a flag;
- Cynthia, NAO duas vezes: o 2o aviso, a pergunta de novo, a fala de antes e a luta com o slot 503 (golpes e niveis
  do time do 0100 na memoria da batalha; modo de QA do qa_liga2: o Tyranitar da prova cheio, os adversarios com 1
  HP); depois a fala, a cura da Joy, ela sai da frente e a FLAG_HT_CYNTHIA_DONE liga; o jogador passa por (18,13) e o
  gatilho nao repete;
- Cynthia ao recarregar a crista (flag ligada pelo PC da prova): ela esta de lado (o jogador chega a 18,13) e a fala
  de depois;
- Joy: antes da Cynthia, a fala, a cura e "fully healed" (paginas das mensagens 0 e 2); depois (flag ligada), a
  mensagem 1 e a 2; a Chansey fala;
- itens: as 8 bolas (trilha 3, crista 2, caverna 3) dao o item e ligam a flag nova (flags.json); a flag emprestada
  de antes continua desligada;
- o montanhista fala; a placa da crista abre a janela de placa do HGSS (placa_visivel do qa_liga);
- selvagens: na grama da trilha, na grama da crista e no chao da caverna comeca uma luta com uma especie e um nivel
  da tabela do GBA daquele mapa (memoria da batalha).
Capturas em PASTA. Uso: qa_storm2.py ROM ESTADO_DO_QUARTO PASTA   (HG_ENGINE: variavel HG)
"""
import json, os, re, struct, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_liga2 import Sessao, REPO, HG, ram, RAM0
from qa_liga3 import Flags
from qa_liga import placa_visivel
from qa_cap1 import walk, advance
import lunia_mundo as L

R28, T31, CABANA, CAVERNA = 32, 90, 296, 462
CYNTHIA = 503
BANCOS = {(371, 1): "Steven: …You’re the new Champion.", (371, 2): "Steven: Metagross and I will rest",
          (371, 3): "Leon: Hold on.", (371, 4): "Leon: Past the gorge",
          (366, 0): "Joy: Oh! You came all the way up here?", (366, 1): "Joy: You got past Cynthia",
          (366, 2): "Joy: Your Pokémon are fully healed.", (366, 3): "Chansey: Chaaan-sey!",
          (636, 1): "Pokémon League Field Post", (636, 3): "Cynthia: Stop right there.", (636, 4): "Will you turn back?",
          (636, 5): "Cynthia: Please, listen to me.", (636, 6): "Cynthia: Thank you.", (636, 7): "Cynthia: …I see.",
          (636, 8): "Cynthia: I saw a determination", (636, 9): "Nurse Joy hurried up",
          (636, 10): "Cynthia: The summit is at the top", (636, 11): "Leon: Past the gorge"}
# (nome, mapa, (x, y) de onde falar, lado, flag nova, flag emprestada antes)
ITENS = [("max_elixir", "StormTrail", (30, 48), "UP", "FLAG_HT_STORM_TRAIL_ITEM_1", "FLAG_HIDE_ITEMBALL_D41R0106_MAX_ELIXIR"),
         ("full_restore_trilha", "StormTrail", (35, 28), "RIGHT", "FLAG_HT_STORM_TRAIL_ITEM_2", "FLAG_HIDE_ITEMBALL_D41R0101_FULL_RESTORE"),
         ("max_revive", "StormTrail", (14, 4), "UP", "FLAG_HT_STORM_TRAIL_ITEM_3", "FLAG_HIDE_ITEMBALL_D41R0106_MAX_REVIVE"),
         ("pp_max", "StormRidge", (26, 43), "UP", "FLAG_HT_STORM_RIDGE_ITEM_1", "FLAG_HIDE_ITEMBALL_D01R0101_PP_MAX"),
         ("full_restore_crista", "StormRidge", (10, 17), "UP", "FLAG_HT_STORM_RIDGE_ITEM_2", "FLAG_HIDE_ITEMBALL_D38R0104_FULL_RESTORE"),
         ("salamencite", None, (18, 3), "UP", "FLAG_HT_HOLLOW_ITEM_1", "FLAG_HIDE_ITEMBALL_D41R0102_PURE_INCENSE"),
         ("garchompite", None, (2, 13), "UP", "FLAG_HT_HOLLOW_ITEM_2", "FLAG_HIDE_ITEMBALL_D41R0102_DAWN_STONE"),
         ("full_restore_caverna", None, (18, 12), "UP", "FLAG_HT_HOLLOW_ITEM_3", "FLAG_HIDE_ITEMBALL_D17R0108_FULL_RESTORE")]
# selvagens: (nome, mapa, ida, volta, passos, mapa do GBA na tabela)
SELVAGENS = [("trilha", "StormTrail", (14, 38), "RIGHT", "LEFT", "MAP_PALM_STORM_TRAIL"),
             ("crista", "StormRidge", (27, 9), "RIGHT", "LEFT", "MAP_PALM_STORM_RIDGE"),
             ("caverna", None, (2, 14), "DOWN", "UP", "MAP_PALM_STORM_HOLLOW")]


def numeros():
    """Flags de Lunia (hollowtide_flags.inc do hg-engine montado) e do HGSS (flags.inc)."""
    f = {k: int(v) for k, v in re.findall(r"\.equ\s+(\w+),\s*(\d+)", open(os.path.join(HG, "data/scr_seq/include/hollowtide_flags.inc")).read())}
    f.update({k: int(v, 0) for k, v in re.findall(r"\.equ\s+(FLAG_\w+)\s*,\s*(0x[0-9A-Fa-f]+|\d+)\b", open(os.path.join(HG, "asm/include/flags.inc")).read())})
    return f


def textos(rom):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "msg_dump.py"), HG, rom, tmp],
                       check=True, capture_output=True)
        bancos = {b: open(os.path.join(tmp, f"{b:03d}.txt"), encoding="utf-8", newline="").read().split("\r\n")
                  for b in {b for b, _ in BANCOS}}
    falhas = [(b, i) for (b, i), ini in BANCOS.items() if i >= len(bancos[b]) or not bancos[b][i].startswith(ini)]
    pag = lambda b, i: bancos[b][i].count("\\r") + 1 if i < len(bancos[b]) else 0
    return falhas, pag


def time_do_slot(slot):
    moves = {k: int(v) for k, v in re.findall(r"#define\s+(MOVE_\w+)\s+(\d+)", open(os.path.join(HG, "include/constants/moves.h")).read())}
    patch = open(os.path.join(REPO, "hollowtide_ds/patches/content/0100-trainers.patch"), encoding="utf-8").read()
    a = patch.index(f"\n+    [{slot}] = {{")
    linhas = []
    for l in patch[a + 1:].split("\n")[1:]:
        if l.startswith("-"):
            continue
        if l[1:].startswith("    [") or l.startswith("@@"):
            break
        linhas.append(l[1:])
    bloco = "\n".join(linhas)
    lv = [int(x) for x in re.findall(r"\.level = (\d+)", bloco)]
    mv = [[moves[m.strip()] for m in x.split(",")] for x in re.findall(r"\.moves = \{ ([^}]*) \}", bloco)]
    return list(zip(lv, mv))


def tabela_gba(mapa):
    """(especies, nivel min, nivel max) da tabela de grama do GBA (src/data/wild_encounters.json)."""
    sp = {k: int(v) for k, v in re.findall(r"#define\s+(SPECIES_\w+)\s+(\d+)", open(os.path.join(HG, "include/constants/species.h")).read())}
    j = json.load(open(os.path.join(REPO, "src/data/wild_encounters.json")))
    for g in j["wild_encounter_groups"]:
        for e in g["encounters"]:
            if e.get("map") == mapa:
                ms = e["land_mons"]["mons"]
                return {sp[m["species"]] for m in ms}, min(m["min_level"] for m in ms), max(m["max_level"] for m in ms)


class Teste(Sessao):
    def __init__(self, v, pasta, rom):
        # sem Sessao.__init__ (ele le os times da Liga); o time da Cynthia sai de time_do_slot
        self.v, self.d, self.pasta, self.ok = v, v.d, pasta, True
        self.fl = Flags(self.d)
        self.num = numeros()

    def flag(self, nome):
        return self.fl(self.num[nome])

    def ir_gba(self, mapa, x, y, cod=b"", lado=1):
        if mapa is None:
            return self.ir(CAVERNA, x, y, cod=cod, lado=lado)
        wx, wz = L.gba(mapa, x, y)
        return self.ir(self.v.hdr(wx, wz), wx, wz, cod=cod, lado=lado)

    def rel(self, mapa):
        w = self.d.where()
        if not w:
            return None
        o = L.ORIGENS[mapa]
        return (w[1] - o[0], w[2] - o[1])

    def parada(self, im):
        """Espera o texto da caixa parar; devolve a ultima captura. Parado = duas amostras seguidas iguais (16 quadros):
        o texto anda de 4 em 4 quadros com pausas de 8 (espacos), e uma amostra so de 8 em 8 podia cair na pausa e dar
        a pagina por pronta no meio."""
        d, iguais = self.d, 0
        for _ in range(40):
            d.wait(8)
            im2 = d.emu.screenshot()
            iguais = iguais + 1 if im2.crop(d.BOX).tobytes() == im.crop(d.BOX).tobytes() else 0
            im = im2
            if iguais >= 2:
                break
        return im

    def pagina(self, ultimo, limite=80):
        """Espera uma pagina nova (texto parado e diferente da ultima); devolve o recorte ou None."""
        d = self.d
        for _ in range(limite):
            im = d.emu.screenshot()
            if d.box_visible(im):
                im = self.parada(im)
                crop = im.crop(d.BOX).tobytes()
                if crop != ultimo and d.box_visible(im):
                    return crop
            d.wait(10)
        return None

    def falas(self, nome, limite=80, tecla="A"):
        """Sessao.falas (qa_liga2) com a espera de texto parado de parada()."""
        d = self.d
        n, ultimo, calmo = 0, None, 0
        for _ in range(limite):
            im = d.emu.screenshot()
            if d.box_visible(im):
                calmo = 0
                im = self.parada(im)
                crop = im.crop(d.BOX).tobytes()
                if crop != ultimo and d.box_visible(im):
                    ultimo = crop
                    n += 1
                    im.crop((0, 0, 256, 192)).save(f"{self.pasta}/{nome}_p{n:02d}.png")
                d.press(tecla, 4, 30)
                continue
            if not d.top_is_field():
                break                                   # comecou a batalha
            calmo += 1
            if calmo >= 6:
                break
            d.wait(20)
        return n

    def ler(self, nome, n, ultimo=None, k0=0):
        """Le n paginas (apertando A depois de cada). Devolve (lidas, ultima)."""
        k = 0
        for _ in range(n):
            c = self.pagina(ultimo)
            if c is None:
                break
            ultimo = c; k += 1
            self.foto(f"{nome}_p{k0 + k:02d}")
            self.d.press("A", 4, 30)
        return k, ultimo

    def pergunta(self, nome, sim, ultimo):
        """A pergunta (sim/nao): espera a pagina e o menu, foto, e escolhe."""
        c = self.pagina(ultimo)
        self.d.wait(40)
        self.foto(nome)
        if sim:
            self.d.press("A", 4, 30)
        else:
            self.d.press("DOWN", 4, 20); self.d.press("A", 4, 30)
        return c

    def luta(self, alvo):
        """Luta inteira apertando A. alvo(r, base) -> chave do Pokemon adversario (ou None); os achados ficam com 1 HP
        e o Tyranitar da prova cheio. Devolve (houve, chaves achadas)."""
        d, mem = self.d, self.d.emu.memory
        achados, houve, calmo = set(), False, 0
        for it in range(2500):
            if not d.top_is_field():
                houve = True; calmo = 0
                if it % 3 == 0:
                    r = ram(d)
                    for base, chave in alvo(r):
                        hp, mx = struct.unpack_from("<iI", r, base + 0x4C)
                        achados.add(chave)
                        if hp > 1:
                            mem.write_long(RAM0 + base + 0x4C, 1)
                    for m in re.finditer(rb"\xf8\x00.{10}\xf2\x00", r, re.S):
                        base = m.start()
                        if r[base + 0x34] == 100:
                            hp, mx = struct.unpack_from("<iI", r, base + 0x4C)
                            if 0 < mx < 1000 and 0 <= hp <= mx:
                                mem.write_long(RAM0 + base + 0x4C, mx)
                                mem.write_long(RAM0 + base + 0x6C, 0)
                                mem.write_byte(RAM0 + base + 0x2C, 10)
                d.press("A", 4, 20)
                continue
            if d.box_visible() and houve:
                break
            calmo += 1
            if houve and calmo >= 10:
                break
            if not houve and calmo >= 40:
                break
            d.wait(15)
        return houve, achados

    def ate_fim(self, nome, fim, limite=300, k0=0, calmo_min=8):
        """Le as paginas ate fim() e nenhuma caixa por calmo_min x 20 quadros (a cura escurece a tela e toca a
        fanfarra entre as falas)."""
        d = self.d
        n, ultimo, calmo = 0, None, 0
        for _ in range(limite):
            c = self.pagina(ultimo, limite=1)
            if c is not None:
                ultimo = c; n += 1; calmo = 0
                self.foto(f"{nome}_p{k0 + n:02d}")
                d.press("A", 4, 30)
                continue
            if d.box_visible():
                d.press("A", 4, 30); continue
            calmo += 1
            if fim() and calmo >= calmo_min:
                break
            d.wait(20)
        return n


def caixa_depois(s, lado):
    d = s.d
    d.press(lado, 4, 20); d.press("A", 4, 40)
    for _ in range(20):
        if d.box_visible() or placa_visivel(d):
            break
        d.wait(10)
    return d.box_visible(), placa_visivel(d)


def steven(s, pag):
    d = s.d
    s.ir_gba("StormTrail", 18, 38, lado=3)
    s.foto("steven_antes")
    s.passo("RIGHT")
    n = s.falas("steven_cena")
    s.confere("steven_cena", n == pag(371, 1) and s.rel("StormTrail") == (19, 38) and s.flag("FLAG_HT_STEVEN_MET"),
              f"paginas={n}/{pag(371, 1)} em {s.rel('StormTrail')} flag={s.flag('FLAG_HT_STEVEN_MET')}")
    s.passo("LEFT"); s.passo("RIGHT"); d.wait(60)
    s.confere("steven_nao_repete", not d.box_visible() and s.rel("StormTrail") == (19, 38), f"{s.rel('StormTrail')}")
    s.passo("RIGHT"); s.passo("RIGHT")
    d.press("RIGHT", 4, 20); d.press("A", 4, 40)
    n = s.falas("steven_depois")
    s.confere("steven_fala_depois", n == pag(371, 2) and s.rel("StormTrail") == (21, 38), f"paginas={n} em {s.rel('StormTrail')}")


def leon(s, pag):
    d = s.d
    s.ir_gba("StormTrail", 9, 22, lado=0)
    s.passo("UP"); s.passo("UP")
    n = s.falas("leon_cena")
    s.confere("leon_cena", n == pag(371, 3) and s.rel("StormTrail") == (9, 20) and s.flag("FLAG_HT_LEON_MET"),
              f"paginas={n}/{pag(371, 3)} em {s.rel('StormTrail')} flag={s.flag('FLAG_HT_LEON_MET')}")
    s.passo("DOWN"); s.passo("UP"); d.wait(60)
    s.confere("leon_nao_repete", not d.box_visible() and s.rel("StormTrail") == (9, 20), f"{s.rel('StormTrail')}")
    s.passo("UP"); s.passo("RIGHT")
    d.press("UP", 4, 20); d.press("A", 4, 40)
    n = s.falas("leon_depois")
    s.confere("leon_fala_depois", n == pag(371, 4) and s.rel("StormTrail") == (10, 19), f"paginas={n} em {s.rel('StormTrail')}")
    # o Leon visto da linha 17, ja na zona do T31 (a copia do objeto): aparece e fala
    s.passo("LEFT"); s.passo("UP"); s.passo("UP"); s.passo("RIGHT"); d.press("DOWN", 4, 40); d.wait(40)
    s.foto("leon_visto_da_linha_17")
    w = d.where()
    d.press("A", 4, 40)
    n = s.falas("leon_da_linha_17")
    s.confere("leon_visto_do_alto_t31", w is not None and w[0] == T31 and s.rel("StormTrail") == (10, 17) and n == pag(636, 11),
              f"paginas={n} em {s.rel('StormTrail')}")


def cynthia_sim(s, pag):
    d = s.d
    s.ir_gba("StormRidge", 17, 15, lado=0)
    s.passo("UP")
    k, ult = s.ler("cynthia_sim_aviso", pag(636, 3))
    s.pergunta("cynthia_sim_pergunta", True, ult)
    n = s.falas("cynthia_sim_obrigada")
    d.wait(60)
    w = s.rel("StormRidge")
    s.confere("cynthia_sim_recua", k == pag(636, 3) and n == pag(636, 6) and w == (17, 15) and d.top_is_field()
              and not s.flag("FLAG_HT_CYNTHIA_DONE"), f"aviso={k} agradece={n} em {w} flag={s.flag('FLAG_HT_CYNTHIA_DONE')}")


def cynthia_nao(s, pag):
    d = s.d
    s.ir_gba("StormRidge", 17, 15, lado=0)
    s.passo("UP")
    k1, ult = s.ler("cynthia_nao_aviso1", pag(636, 3))
    ult = s.pergunta("cynthia_nao_pergunta1", False, ult)
    k2, ult = s.ler("cynthia_nao_aviso2", pag(636, 5), ult)
    ult = s.pergunta("cynthia_nao_pergunta2", False, ult)
    k3 = s.falas("cynthia_antes_da_luta")
    s.confere("cynthia_nao_duas_vezes", k1 == pag(636, 3) and k2 == pag(636, 5) and k3 == pag(636, 7),
              f"aviso1={k1} aviso2={k2} antes={k3}")
    pad = {struct.pack("<4H", *mv): lv for lv, mv in time_do_slot(CYNTHIA)}
    def alvo(r):
        for p, lv in pad.items():
            i = r.find(p)
            while i >= 0:
                base = i - 0x0C
                if r[base + 0x34] == lv:
                    hp, mx = struct.unpack_from("<iI", r, base + 0x4C)
                    if 0 < mx < 1000 and 0 <= hp <= mx:
                        yield base, struct.unpack_from("<H", r, base)[0]
                i = r.find(p, i + 1)
    s.foto("cynthia_luta_inicio")
    houve, especies = s.luta(alvo)
    s.confere("cynthia_luta_slot_503", houve and len(especies) == 6, f"especies={sorted(especies)}")
    n = s.ate_fim("cynthia_depois", lambda: s.flag("FLAG_HT_CYNTHIA_DONE"), calmo_min=15)
    esperadas = pag(636, 8) + pag(636, 9) + pag(636, 10)
    s.confere("cynthia_depois_cura_e_sai", n == esperadas and s.flag("FLAG_HT_CYNTHIA_DONE"),
              f"paginas={n}/{esperadas} flag={s.flag('FLAG_HT_CYNTHIA_DONE')}")
    s.foto("cynthia_de_lado")
    s.passo("RIGHT"); s.passo("UP")
    w = s.rel("StormRidge")
    s.confere("cynthia_saiu_da_frente", w == (18, 13), f"em {w}")
    s.passo("DOWN"); d.wait(60)
    s.confere("cynthia_gatilho_nao_repete", not d.box_visible() and s.rel("StormRidge") == (18, 14), f"{s.rel('StormRidge')}")


def cynthia_recarga(s, pag):
    d = s.d
    s.ir_gba("StormRidge", 18, 15, cod=struct.pack("<2H", 30, s.num["FLAG_HT_CYNTHIA_DONE"]), lado=0)
    s.foto("cynthia_recarga")
    s.passo("UP"); s.passo("UP")
    w = s.rel("StormRidge")
    d.press("RIGHT", 4, 20); d.press("A", 4, 40)
    n = s.falas("cynthia_recarga_fala")
    s.confere("cynthia_de_lado_ao_recarregar", w == (18, 13) and n == pag(636, 10), f"em {w} paginas={n}")


def joy(s, pag):
    d = s.d
    s.ir(CABANA, 2, 5, lado=0)
    s.foto("cabana")
    d.press("UP", 4, 20); d.press("A", 4, 40)
    n = s.ate_fim("joy_antes", lambda: True, calmo_min=30)
    s.confere("joy_cura_antes", n == pag(366, 0) + pag(366, 2), f"paginas={n}/{pag(366, 0) + pag(366, 2)}")
    s.passo("DOWN"); s.passo("DOWN"); s.passo("RIGHT"); s.passo("RIGHT"); s.passo("RIGHT")
    caixa, _ = caixa_depois(s, "RIGHT")
    s.foto("chansey")
    n = s.falas("chansey")
    s.confere("chansey", caixa and n == pag(366, 3), f"em {d.where()} paginas={n}")
    s.ir(CABANA, 2, 5, cod=struct.pack("<2H", 30, s.num["FLAG_HT_CYNTHIA_DONE"]), lado=0)
    d.press("UP", 4, 20); d.press("A", 4, 40)
    n = s.ate_fim("joy_depois", lambda: True, calmo_min=30)
    s.confere("joy_cura_depois", n == pag(366, 1) + pag(366, 2), f"paginas={n}/{pag(366, 1) + pag(366, 2)}")


def itens(s):
    for nome, mapa, (x, y), lado, nova, velha in ITENS:
        s.ir_gba(mapa, x, y)
        antes = s.flag(nova)
        caixa, _ = caixa_depois(s, lado)
        s.foto(f"item_{nome}")
        s.falas(f"item_{nome}")
        s.confere(f"item_{nome}", caixa and antes is False and s.flag(nova) is True and s.flag(velha) is False,
                  f"{nova}: {antes}->{s.flag(nova)}; {velha}={s.flag(velha)}")


def montanhista_e_placa(s):
    s.ir(CAVERNA, 11, 21)
    caixa, _ = caixa_depois(s, "UP")
    s.foto("montanhista"); s.falas("montanhista")
    s.confere("montanhista", caixa)
    s.ir_gba("StormRidge", 16, 38)
    caixa, placa = caixa_depois(s, "UP")
    s.foto("placa_da_crista")
    advance(s.d, 6)
    s.confere("placa_da_crista_janela_de_placa", placa and not caixa, f"placa={placa} caixa_de_fala={caixa}")


def selvagens(s):
    for nome, mapa, (x, y), ida, volta, gba in SELVAGENS:
        especies, lmin, lmax = tabela_gba(gba)
        s.ir_gba(mapa, x, y)
        d = s.d
        def alvo(r):
            for sp in especies:
                i = r.find(struct.pack("<H", sp))
                while i >= 0:
                    if i + 0x70 < len(r) and lmin <= r[i + 0x34] <= lmax:
                        hp, mx = struct.unpack_from("<iI", r, i + 0x4C)
                        mv = struct.unpack_from("<4H", r, i + 0x0C)
                        if 0 < mx < 1000 and 0 <= hp <= mx and all(m < 1000 for m in mv) and mv[0]:
                            yield i, (sp, r[i + 0x34])
                    i = r.find(struct.pack("<H", sp), i + 1)
        houve = False
        for k in range(120):
            walk(d, [ida if k % 2 == 0 else volta]); d.wait(6)
            if not d.top_is_field():
                houve = True
                break
        d.wait(120)
        s.foto(f"selvagem_{nome}")
        achado = set()
        if houve:
            _, achado = s.luta(alvo)
            advance(d, 6); d.wait(60)
        s.confere(f"selvagem_{nome}", houve and len(achado) >= 1, f"{sorted(achado)} (tabela {gba}: Nv {lmin}-{lmax})")


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    falhas, pag = textos(rom)
    print(f"{'textos_no_rom':32} {falhas or ''} {'ok' if not falhas else 'FALHOU'}")
    v = Visita(rom, estado, pasta)
    s = Teste(v, pasta, rom)
    s.ok &= not falhas
    for caso in (steven, leon, cynthia_sim, cynthia_nao, cynthia_recarga, joy):
        caso(s, pag)
    itens(s)
    montanhista_e_placa(s)
    selvagens(s)
    print("RESULTADO Storm Mountain (eventos):", "ok" if s.ok else "FALHOU")
    return s.ok


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    sys.exit(0 if main(*a[:3]) else 1)
