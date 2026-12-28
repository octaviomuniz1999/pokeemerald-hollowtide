#!/usr/bin/env python3
"""Teste dirigido do cume da Storm Mountain e do epilogo (17/12, Cap. 12 etapa 2b), na ROM de conteudo + provas/visual
+ provas/porygon (warp pelo PC do quarto; comandos de script escritos na RAM antes do warp, como no qa_storm2).
90 = MAP_T31 (a crista e o cume), 526 = MAP_D52R0103 (o epilogo, "Marine Cave"), 462 = MAP_D41R0105 (a caverna),
435 = MAP_T05R0201 (a pousada de Passway). Coordenadas do GBA (lunia_mundo.gba) no cume.

Casos:
- textos no ROM: as falas do GBA nos bancos 636 (cume, 12-26), 150 (epilogo, 0-2) e 478 (hospede, 8-9);
- clima: os headers da trilha (32) e da crista/cume (90) com trovoada (byte +20 = 4) na ROM pronta;
- vento: antes do Tavinho, subir para (7,14) mostra a fala do vento e o jogador desce para (7,15), sem entrar;
- antes da cena: o Doge nao esta no cume (o jogador anda ate 12,15) e o Tavinho, de lado, nao fala;
- a cena (11-12,9): o jogador olha para cima, a fala, o grito do Kyogre, a outra fala e a luta com o slot 476 (os 6
  niveis do time do 0100 na memoria da batalha; o Kyogre vira Primal ao entrar: forma 1); modo de QA do
  qa_liga2 (o Tyranitar da prova cheio, os adversarios com 1 HP); depois o Medalhao, o Doge chega, a entrega com a
  tela escurecendo, FLAG_HT_SUMMIT_DONE e o warp para o epilogo (526, 19,15) com VAR_HT_EPILOGUE = 1;
- o epilogo: as tres falas, o Kyogre some, VAR_HT_EPILOGUE = 2 e a volta ao cume (11,8);
- o fim: as falas da volta, a tela final, o Mega Ring (FLAG_HT_RECEIVED_KEY_STONE, FLAG_MEGA_EVOLUTION_ENABLED e o item
  696 na bolsa), VAR_HT_EPILOGUE = 3; o Doge em (12,7) fala a fala de depois; o Tavinho a dele; ao voltar ao cume a
  cena do fim nao repete e o Doge continua la;
- vento depois: (7,14) sem fala e a boca leva a caverna (462);
- reserva do Mega Ring: com o epilogo visto e sem o Mega Ring, falar com o Doge entrega o Mega Ring;
- hospede da pousada: sem flags a fala base (478/1); com FLAG_HT_VOLTARA_DONE a dos trens (8); com
  FLAG_HT_POSTGAME_DATA a da trilha do cume (9), mesmo com a de Voltara.
Capturas em PASTA. Uso: qa_storm3.py ROM ESTADO_DO_QUARTO PASTA   (HG_ENGINE: variavel HG)
"""
import os, re, struct, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_liga2 import HG, ram, RAM0
from qa_cap1 import walk, advance
from qa_storm2 import Teste, time_do_slot, caixa_depois
from hgss_catalog import HDR
import lunia_mundo as L
from ds_driver import DS

DS_BOX = DS.BOX

T31, EPILOGO, CAVERNA, POUSADA = 90, 526, 462, 435
TAVINHO = 476
TAVINHO_OBJ, DOGE_OBJ = 7, 8
ITEM_MEGA_RING = 696
FLAG_MEGA = 2518                          # FLAG_MEGA_EVOLUTION_ENABLED (config.h do hg-engine)
KYOGRE = 382                              # no hg-engine o Primal e o mesmo SPECIES_KYOGRE com form_no 1 (mega.c)
SETFLAG, SETVAR = 30, 41
BANCOS = {(636, 12): "???: …So the League sent someone else.", (636, 13): "Tavinho: If I can’t protect everyone",
          (636, 14): "{STRVAR_1 3, 0, 0}’s Atlas Medallion", (636, 15): "Tavinho: I spent so long",
          (636, 16): "Doge: Tavinho!", (636, 17): "Tavinho: Doge…", (636, 18): "Tavinho handed Kyogre’s",
          (636, 19): "Hours later, Doge came back", (636, 20): "Doge: Kyogre is resting",
          (636, 21): "No one has to carry the world alone.", (636, 22): "Tavinho: Thank you,",
          (636, 23): "Doge: A friendly rematch someday?", (636, 24): "Doge: Oh, one more thing,",
          (636, 25): "Doge: A Key Stone needs a Mega Stone", (636, 26): "A fierce wind howls out of the cave.",
          (150, 0): "Marine Cave, Hoenn.", (150, 1): "Doge: Rest, big guy.", (150, 2): "Kyogre returned to the depths",
          (478, 1): "The road to Voltara is open again", (478, 8): "Voltara has power again",
          (478, 9): "They opened the trail to the summit."}


def textos(rom):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "msg_dump.py"), HG, rom, tmp],
                       check=True, capture_output=True)
        bancos = {b: open(os.path.join(tmp, f"{b:03d}.txt"), encoding="utf-8", newline="").read().split("\r\n")
                  for b in {b for b, _ in BANCOS}}
    falhas = [(b, i) for (b, i), ini in BANCOS.items() if i >= len(bancos[b]) or not bancos[b][i].startswith(ini)]
    pag = lambda b, i: bancos[b][i].count("\\r") + 1 if i < len(bancos[b]) else 0
    return falhas, pag


def clima(rom):
    """Byte +20 dos headers 32 e 90 na tabela do arm9 da ROM pronta."""
    import ndspy.rom
    a9 = ndspy.rom.NintendoDSRom.fromFile(rom).loadArm9()
    sec = next(s for s in a9.sections if s.ramAddress <= HDR < s.ramAddress + len(s.data))
    return {h: sec.data[HDR - sec.ramAddress + 24 * h + 20] for h in (32, 90)}


def continua(a, b):
    """b e a mesma pagina de a, so mais escrita (a captura de a pegou a impressao parada no meio): todo pixel escuro
    (texto) de a esta igual em b. Com chuva e trovoada a impressao letra a letra as vezes para alguns quadros."""
    if a is None or len(a) != len(b):
        return False
    x0, y0, x1, y1 = DS_BOX
    n = len(a) // ((x1 - x0) * (y1 - y0))                     # bytes por pixel da captura (RGB ou RGBA)
    return all(a[i:i + 3] == b[i:i + 3] for i in range(0, len(a), n) if sum(a[i:i + 3]) < 400)


class Cume(Teste):
    def falas(self, nome, limite=80, tecla="A"):
        """Como o Sessao.falas, mas uma pagina capturada no meio da impressao nao conta duas vezes (continua)."""
        d = self.d
        n, ultimo, calmo = 0, None, 0
        for _ in range(limite):
            im = d.emu.screenshot()
            if d.box_visible(im):
                calmo = 0
                for _ in range(40):
                    d.wait(8)
                    im2 = d.emu.screenshot()
                    if im2.crop(d.BOX).tobytes() == im.crop(d.BOX).tobytes():
                        break
                    im = im2
                crop = im.crop(d.BOX).tobytes()
                if crop != ultimo and d.box_visible(im):
                    if not continua(ultimo, crop):
                        n += 1
                    ultimo = crop
                    im.crop((0, 0, 256, 192)).save(f"{self.pasta}/{nome}_p{n:02d}.png")
                d.press(tecla, 4, 30)
                continue
            if not d.top_is_field():
                break
            calmo += 1
            if calmo >= 6:
                break
            d.wait(20)
        return n

    def var(self, v):
        p = self.fl.p
        if not (0x02000000 <= p < 0x02400000):
            return None
        return self.d.emu.memory.unsigned.read_short(p + (v - 0x4000) * 2)

    def epi(self):
        return self.var(self.num["VAR_HT_EPILOGUE"])

    def mapa(self):
        w = self.d.where()
        return w[0] if w else None

    def ate(self, nome, fim, limite=400, calmo_min=8, k0=0, parar=None):
        """Le as paginas (uma captura por pagina) ate fim() e calmo_min x 20 quadros sem caixa, ou logo que parar()
        (troca de mapa: a cena do mapa novo comeca sozinha). Devolve o numero de paginas."""
        d = self.d
        n, ultimo, calmo = 0, None, 0
        for _ in range(limite):
            if parar is not None and parar():
                break
            c = self.pagina(ultimo, limite=1)
            if c is not None:
                n += 0 if continua(ultimo, c) else 1
                ultimo = c; calmo = 0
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


def vento_antes(s, pag):
    d = s.d
    s.ir_gba("StormSummit", 7, 15, lado=0)
    s.foto("vento_antes_chegada")
    s.passo("UP")
    n = s.falas("vento_antes")
    d.wait(60)
    w = s.rel("StormSummit")
    s.confere("vento_fecha_a_caverna", n == pag(636, 26) and w == (7, 15) and s.mapa() == T31,
              f"paginas={n}/{pag(636, 26)} em {w}")


def antes_da_cena(s, pag):
    d = s.d
    s.ir_gba("StormSummit", 12, 17, lado=0)
    s.passo("UP"); s.passo("UP")
    w = s.rel("StormSummit")
    s.confere("doge_escondido_antes", w == (12, 15), f"em {w}")
    s.ir_gba("StormSummit", 10, 6, lado=3)
    d.press("RIGHT", 4, 20); d.press("A", 4, 40); d.wait(60)
    s.foto("tavinho_antes")
    caixa = d.box_visible()
    s.confere("tavinho_antes_nao_fala", not caixa and s.rel("StormSummit") == (10, 6), f"caixa={caixa}")
    advance(d, 2)


def cena(s, pag):
    d = s.d
    s.ir_gba("StormSummit", 11, 10, lado=0)
    s.foto("cena_chegada")
    s.passo("UP")
    k1, ult = s.ler("cena_intro", pag(636, 12))
    k2, ult = s.ler("cena_antes_da_luta", pag(636, 13), ult)
    s.confere("cena_falas_antes_da_luta", k1 == pag(636, 12) and k2 == pag(636, 13) and s.rel("StormSummit") == (11, 9),
              f"intro={k1}/{pag(636, 12)} antes={k2}/{pag(636, 13)} em {s.rel('StormSummit')}")
    time = time_do_slot(TAVINHO)
    pad = {struct.pack("<4H", *mv): lv for lv, mv in time}
    especies, formas = set(), set()
    def alvo(r):
        for p, lv in pad.items():
            i = r.find(p)
            while i >= 0:
                base = i - 0x0C
                if r[base + 0x34] == lv:
                    hp, mx = struct.unpack_from("<iI", r, base + 0x4C)
                    if 0 < mx < 1000 and 0 <= hp <= mx:
                        especies.add(struct.unpack_from("<H", r, base)[0])
                        if lv == 94:
                            formas.add(r[base + 0x26] & 0x1F)   # BattlePokemon.form_no (o Primal e a forma 1)
                        yield base, lv
                i = r.find(p, i + 1)
    for _ in range(60):
        if not d.top_is_field():
            break
        d.wait(10)
    d.wait(200)
    s.foto("cena_luta_inicio")
    houve, niveis = s.luta(alvo)
    s.confere("tavinho_luta_slot_476", houve and niveis == {lv for lv, _ in time},
              f"niveis={sorted(niveis)} especies={sorted(especies)}")
    s.confere("tavinho_kyogre_primal", KYOGRE in especies and 1 in formas, f"formas do Kyogre={sorted(formas)}")
    # depois da luta: Medalhao, Doge, entrega (tela escura) e o warp para o epilogo
    esperadas = sum(pag(636, i) for i in (14, 15, 16, 17, 18))
    n = s.ate("cena_depois", lambda: False, limite=500, parar=lambda: s.mapa() == EPILOGO)
    s.confere("cena_depois_ate_o_epilogo", s.flag("FLAG_HT_SUMMIT_DONE") and s.mapa() == EPILOGO and n == esperadas,
              f"paginas={n}/{esperadas} flag={s.flag('FLAG_HT_SUMMIT_DONE')} mapa={s.mapa()}")


def epilogo(s, pag):
    d = s.d
    for _ in range(40):
        w = d.where()
        if w and w[0] == EPILOGO and w[1:] == (19, 15):
            break
        d.wait(10)
    s.confere("epilogo_chegada", w is not None and w[0] == EPILOGO and w[1:] == (19, 15) and s.epi() == 1,
              f"VAR_HT_EPILOGUE={s.epi()}")
    esperadas = sum(pag(150, i) for i in (0, 1, 2))
    d.wait(30)
    s.foto("epilogo_inicio")
    n = s.ate("epilogo", lambda: False, limite=400, parar=lambda: s.mapa() == T31)
    for _ in range(40):
        w = d.where()
        if w and w[0] == T31 and w[1:] == L.gba("StormSummit", 11, 8):
            break
        d.wait(10)
    s.confere("epilogo_cena_e_volta", n == esperadas and s.mapa() == T31 and s.epi() in (2, 3)
              and s.rel("StormSummit") == (11, 8), f"paginas={n}/{esperadas} em {s.rel('StormSummit')} VAR={s.epi()}")


def fim(s, pag):
    d = s.d
    antes = ram(d).count(struct.pack("<HH", ITEM_MEGA_RING, 1))
    esperadas = sum(pag(636, i) for i in (19, 20, 21, 24, 25))
    n = s.ate("fim", lambda: s.flag("FLAG_HT_RECEIVED_KEY_STONE") is True, limite=500, calmo_min=12)
    depois = ram(d).count(struct.pack("<HH", ITEM_MEGA_RING, 1))
    s.confere("fim_falas_e_mega_ring", n >= esperadas and s.flag("FLAG_HT_RECEIVED_KEY_STONE")
              and s.fl(FLAG_MEGA) and depois > antes and s.epi() == 3,
              f"paginas={n} (>= {esperadas}) key_stone={s.flag('FLAG_HT_RECEIVED_KEY_STONE')} "
              f"mega={s.fl(FLAG_MEGA)} item {antes}->{depois} VAR={s.epi()}")
    s.foto("fim_cume_depois")
    # o Doge em (12,7) olhando para baixo: o jogador esta em (11,8); fala de depois
    s.passo("RIGHT")
    d.press("UP", 4, 20); d.press("A", 4, 40)
    n = s.falas("doge_depois")
    s.confere("doge_fala_depois", n == pag(636, 23) and s.rel("StormSummit") == (12, 8), f"paginas={n} em {s.rel('StormSummit')}")
    # o Tavinho (11,6): de (11,7)
    s.passo("LEFT"); s.passo("UP")
    d.press("UP", 4, 20); d.press("A", 4, 40)
    n = s.falas("tavinho_depois")
    s.confere("tavinho_fala_depois", n == pag(636, 22) and s.rel("StormSummit") == (11, 7), f"paginas={n} em {s.rel('StormSummit')}")
    # pela caverna e de volta (o mapa recarrega): a cena do fim nao repete e o Doge continua em (12,7)
    for t in ["DOWN"] * 7 + ["LEFT"] * 4:
        s.passo(t)
    walk(d, ["UP"]); d.wait(30)                          # (24/12) a boca de caverna (0x6E) dispara com o jogador ja no tile
    if s.mapa() != CAVERNA:
        walk(d, ["UP"])
    for _ in range(40):
        if s.mapa() == CAVERNA:
            break
        d.wait(10)
    d.wait(120)
    for _ in range(6):
        if s.mapa() == T31:
            break
        walk(d, ["DOWN"]); d.wait(30)
    for _ in range(40):
        if s.mapa() == T31:
            break
        d.wait(10)
    d.wait(150)
    caixa = d.box_visible()
    s.foto("fim_volta_ao_cume")
    if s.rel("StormSummit") == (7, 13):
        s.passo("DOWN")
    for t in ["RIGHT"] * 4 + ["UP"] * 6 + ["RIGHT"]:
        s.passo(t)
    w = s.rel("StormSummit")
    d.press("UP", 4, 20); d.press("A", 4, 40)
    n = s.falas("doge_na_volta")
    s.confere("fim_nao_repete_doge_fica", not caixa and s.epi() == 3 and w == (12, 8) and n == pag(636, 23),
              f"caixa={caixa} VAR={s.epi()} em {w} paginas={n}")


def vento_depois(s, pag):
    d = s.d
    cod = struct.pack("<2H", SETFLAG, s.num["FLAG_HT_SUMMIT_DONE"])
    s.ir_gba("StormSummit", 7, 15, cod=cod, lado=0)
    s.passo("UP")
    d.wait(40)
    caixa = d.box_visible()
    w = s.rel("StormSummit")
    walk(d, ["UP"]); d.wait(30)                          # (24/12) a boca de caverna (0x6E) dispara com o jogador ja no tile
    if s.mapa() != CAVERNA:
        walk(d, ["UP"])
    for _ in range(40):
        if s.mapa() == CAVERNA:
            break
        d.wait(10)
    d.wait(60)
    s.foto("vento_depois_caverna")
    s.confere("vento_depois_abre", not caixa and w == (7, 14) and s.mapa() == CAVERNA, f"caixa={caixa} em {w} mapa={s.mapa()}")


def reserva_mega_ring(s, pag):
    d = s.d
    cod = (struct.pack("<2H", SETFLAG, s.num["FLAG_HT_SUMMIT_DONE"]) +
           struct.pack("<3H", SETVAR, s.num["VAR_HT_EPILOGUE"], 3))
    s.ir_gba("StormSummit", 12, 8, cod=cod, lado=0)
    s.foto("reserva_chegada")
    antes = s.flag("FLAG_HT_RECEIVED_KEY_STONE")
    d.press("UP", 4, 20); d.press("A", 4, 40)
    n = s.ate("reserva", lambda: s.flag("FLAG_HT_RECEIVED_KEY_STONE") is True, limite=200, calmo_min=8)
    s.confere("reserva_doge_da_o_mega_ring", antes is False and s.flag("FLAG_HT_RECEIVED_KEY_STONE") and s.fl(FLAG_MEGA)
              and n >= pag(636, 24) + pag(636, 25), f"paginas={n} antes={antes}")


def hospede(s, pag):
    casos = [("hospede_base", b"", 1), ("hospede_voltara", struct.pack("<2H", SETFLAG, s.num["FLAG_HT_VOLTARA_DONE"]), 8),
             ("hospede_pos_jogo", struct.pack("<2H", SETFLAG, s.num["FLAG_HT_VOLTARA_DONE"]) +
              struct.pack("<2H", SETFLAG, s.num["FLAG_HT_POSTGAME_DATA"]), 9)]
    for nome, cod, msg in casos:
        s.ir(POUSADA, 5, 6, cod=cod, lado=0)
        caixa, _ = caixa_depois(s, "UP")
        s.foto(nome)
        n = s.falas(nome)
        s.confere(nome, caixa and n == pag(478, msg), f"paginas={n}/{pag(478, msg)} (478/{msg})")


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    falhas, pag = textos(rom)
    print(f"{'textos_no_rom':32} {falhas or ''} {'ok' if not falhas else 'FALHOU'}")
    c = clima(rom)
    print(f"{'clima_trovoada_headers':32} {c} {'ok' if c == {32: 4, 90: 4} else 'FALHOU'}")
    v = Visita(rom, estado, pasta)
    s = Cume(v, pasta, rom)
    s.num.update({k: int(v_) for k, v_ in re.findall(r"\.equ\s+(VAR_\w+),\s*(\d+)",
                                                     open(os.path.join(HG, "data/scr_seq/include/hollowtide_flags.inc")).read())})
    s.ok &= not falhas and c == {32: 4, 90: 4}
    for caso in (vento_antes, antes_da_cena, cena, epilogo, fim, vento_depois, reserva_mega_ring, hospede):
        caso(s, pag)
    print("RESULTADO Storm Summit (cume e epilogo):", "ok" if s.ok else "FALHOU")
    return s.ok


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    sys.exit(0 if main(*a[:3]) else 1)
