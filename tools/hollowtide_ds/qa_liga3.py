#!/usr/bin/env python3
"""Teste dirigido da sala do campeao e do Hall da Fama (17/12, Liga etapa 3), na ROM de conteudo + provas/visual +
provas/porygon (warp pelo PC do quarto). 304 = MAP_T10R0501 (a sala do Pkas), 305 = MAP_T10R0601 (a sala do campeao),
306 = MAP_T10R0701 (o Hall da Fama), 64 = MAP_T20R0202 (o quarto, na casa de Dawnmere).

Casos:
- textos no ROM: as falas do GBA nos bancos 527 (o Doge na sala do campeao) e 528 (o Doge no Hall da Fama);
- com as 4 vitorias da Elite (o PC da prova escreve na RAM setflag FLAG_DEFEATED_WILL/KOGA/BRUNO/KAREN e a porta da
  sala do Pkas aberta antes do warp), a porta da sala do Pkas leva a sala do campeao;
- o gatilho do meio da sala leva o jogador ate o Doge: a fala de antes (varias paginas, com o nome do jogador);
- a luta com o slot 511 (os golpes e niveis dos Pokemon do adversario na memoria da batalha batem com o time do Doge
  no 0100, e com nenhum slot da Elite), com o modo de QA do qa_liga2 (Tyranitar cheio, adversarios com 1 HP);
- depois da luta: a fala de depois e o "come with me", e o Doge leva o jogador ao Hall da Fama (o mapa troca sozinho);
- no Hall: as duas falas do Doge, o registro (a tela do campo sai: animacao do Hall da Fama), o save do jogo e os
  creditos (o robo aperta A; o jogo volta sozinho a tela de titulo) e o CONTINUE no mesmo console volta ao quarto;
- SAVE/CONTINUE de verdade: o emulador fecha e abre de novo (sem savestate), CONTINUE -> o quarto (64);
- flags (lidas na RAM, no ScriptState que CheckScriptFlagPassSave recebe; flags em +0x2E0): FLAG_GAME_CLEAR desligada
  antes e ligada depois; FLAG_HT_GIFT_ROTOM (FLAG_CAUGHT_MEWTWO, ligada pelo teste antes) e FLAG_HT_VOLTARA_RELAY_1
  (FLAG_CAUGHT_ZAPDOS, desligada) nao mudam com o Hall da Fama;
- jogo livre depois: o jogador anda no quarto (captura).
Capturas em PASTA (<caso>_pNN.png para as falas; creditos_NNN.png; quarto_*.png).
Uso: qa_liga3.py ROM ESTADO_DO_QUARTO PASTA   (HG_ENGINE: variavel HG, padrao /home/user/blurosie/hg-engine)
"""
import json, os, re, struct, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from ds_driver import DS
from qa_visual import Visita
from qa_liga2 import Sessao, REPO, HG
from qa_cap1 import walk, advance
from qa_save import dsv

PKAS, CAMPEAO, HALL, QUARTO = 304, 305, 306, 64
DOGE, LATIOS = 511, 381
CHECKFLAG = 0x020665AC                   # CheckScriptFlagPassSave(ScriptState *, u16) (rom.ld do hg-engine)
FLAGS_OFS = 0x170 * 2                     # ScriptState: u16 vars[0x170]; u8 flags[...]
FLAG_DEFEATED = (228, 229, 230, 231)      # FLAG_DEFEATED_WILL, _KOGA, _BRUNO, _KAREN
FLAG_HIDE_KARENS_ROOM_EXIT = 532
FLAG_GAME_CLEAR = 2404
FLAG_HT_GIFT_ROTOM, FLAG_HT_VOLTARA_RELAY_1 = 363, 330   # FLAG_CAUGHT_MEWTWO, FLAG_CAUGHT_ZAPDOS (flags.json)
TEXTOS = {(527, 0): "Doge: So you’re", (527, 2): "Doge: The title is yours.", (527, 4): "Doge: Come with me.",
          (528, 0): "Doge: This is the Hall of Fame.", (528, 1): "Doge: Now it’s your turn."}


def time_doge():
    """Time do slot 511 no 0100 (nivel e golpes de cada Pokemon)."""
    moves = {k: int(v) for k, v in re.findall(r"#define\s+(MOVE_\w+)\s+(\d+)", open(os.path.join(HG, "include/constants/moves.h")).read())}
    patch = open(os.path.join(REPO, "hollowtide_ds/patches/content/0100-trainers.patch"), encoding="utf-8").read()
    a = patch.index(f"\n+    [{DOGE}] = {{")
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
    assert len(lv) == len(mv) == 6
    return list(zip(lv, mv))


def textos_no_rom(rom):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "msg_dump.py"), HG, rom, tmp],
                       check=True, capture_output=True)
        falhas = []
        for (banco, i), ini in TEXTOS.items():
            msgs = open(os.path.join(tmp, f"{banco:03d}.txt"), encoding="utf-8", newline="").read().split("\r\n")
            if i >= len(msgs) or not msgs[i].startswith(ini):
                falhas.append((banco, i, msgs[i][:40] if i < len(msgs) else None))
    return falhas


class Flags:
    """Le flags do save na RAM: o ponteiro do ScriptState vem do 1o argumento de CheckScriptFlagPassSave."""
    def __init__(self, d):
        self.d, self.p = d, 0
        d.emu.memory.register_exec(CHECKFLAG, self._hook)

    def _hook(self, addr, size):
        self.p = self.d.emu.memory.register_arm9.r0

    def __call__(self, f):
        if not (0x02000000 <= self.p < 0x02400000):
            return None
        b = self.d.emu.memory.unsigned[self.p + FLAGS_OFS + f // 8]
        return bool(b >> (f % 8) & 1)

    def todas(self):
        return {"GAME_CLEAR": self(FLAG_GAME_CLEAR), "HT_GIFT_ROTOM": self(FLAG_HT_GIFT_ROTOM),
                "HT_VOLTARA_RELAY_1": self(FLAG_HT_VOLTARA_RELAY_1)}


def ler_ate(s, nome, fim, limite=600):
    """Le as falas (uma captura por pagina nova) ate fim() ser verdade; devolve o numero de paginas."""
    d = s.d
    n, ultimo = 0, None
    for _ in range(limite):
        if fim():
            break
        im = d.emu.screenshot()
        if d.box_visible(im):
            for _ in range(40):
                d.wait(8)
                im2 = d.emu.screenshot()
                if im2.crop(d.BOX).tobytes() == im.crop(d.BOX).tobytes():
                    break
                im = im2
            crop = im.crop(d.BOX).tobytes()
            if crop != ultimo and d.box_visible(im):
                ultimo = crop
                n += 1
                im.crop((0, 0, 256, 192)).save(f"{s.pasta}/{nome}_p{n:02d}.png")
            d.press("A", 4, 30)
            continue
        d.wait(15)
    return n


def campeao(s, fl):
    d = s.d
    cod = b"".join(struct.pack("<2H", 30, f) for f in FLAG_DEFEATED + (FLAG_HIDE_KARENS_ROOM_EXIT, FLAG_HT_GIFT_ROTOM))
    s.ir(PKAS, 6, 22, cod=cod, lado=0)
    antes = fl.todas()
    s.confere("flags_antes", antes == {"GAME_CLEAR": False, "HT_GIFT_ROTOM": True, "HT_VOLTARA_RELAY_1": False}, str(antes))
    # a porta da sala do Pkas (aberta pelas 4 vitorias) leva a sala do campeao; a entrada anda o jogador ate (6,22)
    s.passo("LEFT"); s.ate_parar("UP", 16, mapa_fim=CAMPEAO)
    d.wait(300)
    w = d.where()
    s.foto("sala_do_campeao")
    s.confere("entra_na_sala_do_campeao", w is not None and w[0] == CAMPEAO and w[1:] == (6, 22), f"-> {w}")
    if not (w and w[0] == CAMPEAO):
        return False
    # a porta de tras fechou: descendo, o jogador para antes da saida (6,28)
    s.ate_parar("DOWN", 8)
    w = d.where()
    s.confere("porta_de_tras_fechada", w[0] == CAMPEAO and w[2] < 28, f"-> {w}")
    # o gatilho (linha 10) leva o jogador ate o Doge e ele fala
    for _ in range(20):
        walk(d, ["UP"]); d.wait(10)
        if d.box_visible():
            break
    w = d.where()
    n = s.falas("doge_antes")
    s.confere("doge_fala_antes", n >= 6 and w is not None and w[1:] == (6, 8), f"paginas={n} em {w}")
    houve, achados, especies = s.batalha(DOGE)
    s.confere(f"luta_slot_{DOGE}", houve and achados == {DOGE} and LATIOS in especies,
              f"(TRAINER_WALLACE) slots={sorted(achados)} especies={sorted(especies)}")
    # depois: a fala de depois e o "come with me"; o Doge leva o jogador ao Hall da Fama
    n = ler_ate(s, "doge_depois", lambda: (d.where() or (0,))[0] == HALL)
    w = d.where()
    s.confere("doge_fala_depois_e_leva_ao_hall", n >= 4 and w is not None and w[0] == HALL, f"paginas={n} -> {w}")
    return w is not None and w[0] == HALL


def hall(s, fl, rom):
    d = s.d
    d.wait(60)
    s.foto("hall_entrada")
    n = ler_ate(s, "hall_doge", lambda: not d.top_is_field() and not d.box_visible())
    w = d.where()
    s.confere("hall_falas_do_doge", n >= 5 and w is not None and w[0] == HALL and w[1:] == (6, 4), f"paginas={n} em {w}")
    dsv0 = dsv(rom)[1]
    # registro, save e creditos: o robo aperta A; o jogo volta sozinho ao titulo e o CONTINUE leva ao quarto
    viu_creditos, quadros, k = False, 0, 0
    for i in range(1500):
        if i % 20 == 0:
            d.emu.screenshot().crop((0, 0, 256, 192)).save(f"{s.pasta}/creditos_{k:03d}.png"); k += 1
        d.press("A", 4, 30); quadros += 34
        w = d.where()
        if w is None:
            viu_creditos = True
        if viu_creditos and w and w[0] == QUARTO and d.top_is_field():
            break
    d.wait(200)
    w = d.where()
    s.foto("quarto_mesmo_console")
    dsv1 = dsv(rom)[1]
    s.confere("creditos_e_volta_ao_quarto", viu_creditos and w is not None and w[0] == QUARTO,
              f"-> {w} ({quadros} quadros)")
    s.confere("hall_salvou_o_jogo", dsv1 != dsv0 and "nao existe" not in dsv1, f"dsv: {dsv1}")
    depois = fl.todas()
    s.confere("flags_mesmo_console", depois == {"GAME_CLEAR": True, "HT_GIFT_ROTOM": True, "HT_VOLTARA_RELAY_1": False},
              str(depois))


def continuar(rom, pasta):
    """Emulador novo (sem savestate): titulo -> CONTINUE -> o quarto; flags e jogo livre."""
    from qa_poscreditos import falas, espera_caixa      # aqui dentro: o qa_poscreditos importa este modulo
    d = DS(rom)
    fl = Flags(d)
    # 17/12: a cena do PC do pos-creditos (testada no qa_poscreditos.py) roda sozinha no CONTINUE, com pausas sem caixa
    # entre as falas; como la, para de apertar quando a caixa ou o campo aparece, espera a cena e le ate o fim
    for i in range(200):
        d.wait(60)
        if d.box_visible() or (d.top_is_field() and (i > 10 or fl.p)):
            break
        d.press("START" if i % 2 else "A", 4, 30)
    if espera_caixa(d, 900):
        falas(d, pasta, "pc")
    d.wait(60)
    d.press("DOWN", 16, 30); d.press("UP", 16, 30)      # o gancho do avatar so dispara quando o jogador anda
    w0 = d.where()
    d.emu.screenshot().crop((0, 0, 256, 192)).save(f"{pasta}/quarto_continue.png")
    flags = fl.todas()
    # jogo livre: anda pelo quarto
    walk(d, ["LEFT", "LEFT", "DOWN"]); d.wait(30)
    w1 = d.where()
    d.emu.screenshot().crop((0, 0, 256, 192)).save(f"{pasta}/quarto_andando.png")
    d.emu.close()
    print("CONTINUAR", json.dumps([w0, w1, flags]))


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    p = dsv(rom)[0]
    if os.path.exists(p):
        os.replace(p, p + ".qa_liga3")                 # o save que conta e o do Hall da Fama; o antigo volta no fim
    falhas = textos_no_rom(rom)
    ok = not falhas
    print(f"{'textos_no_rom':32} {falhas} {'ok' if ok else 'FALHOU'}")
    v = Visita(rom, estado, pasta)
    s = Sessao(v, pasta)
    s.ok &= ok
    s.times[DOGE] = time_doge()
    fl = Flags(s.d)
    if campeao(s, fl):
        hall(s, fl, rom)
    else:
        s.ok = False
    s.d.emu.close()
    # o console fecha; um processo novo liga o emulador de novo (como no qa_save)
    r = subprocess.run([sys.executable, os.path.abspath(__file__), "--continuar", rom, pasta], capture_output=True, text=True)
    linha = [l for l in r.stdout.splitlines() if l.startswith("CONTINUAR ")]
    w0, w1, flags = json.loads(linha[-1][10:]) if linha else (None, None, None)
    if not linha:
        print(r.stdout[-2000:], r.stderr[-2000:])
    w0, w1 = (tuple(w0) if w0 else None), (tuple(w1) if w1 else None)
    ok = w0 is not None and w0[0] == QUARTO
    s.ok &= ok
    print(f"{'save_continue_quarto':32} {w0} {'ok' if ok else 'FALHOU'}")
    ok = flags == {"GAME_CLEAR": True, "HT_GIFT_ROTOM": True, "HT_VOLTARA_RELAY_1": False}
    s.ok &= ok
    print(f"{'flags_depois_do_continue':32} {flags} {'ok' if ok else 'FALHOU'}")
    ok = w1 is not None and w0 is not None and w1[0] == QUARTO and w1 != w0
    s.ok &= ok
    print(f"{'jogo_livre_no_quarto':32} {w0} -> {w1} {'ok' if ok else 'FALHOU'}")
    if os.path.exists(p):
        os.remove(p)                                   # o save do teste sai; o que havia antes volta
    if os.path.exists(p + ".qa_liga3"):
        os.replace(p + ".qa_liga3", p)
    print("RESULTADO Liga, campeao e Hall da Fama:", "ok" if s.ok else "FALHOU")
    return s.ok


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if "--continuar" in sys.argv:
        continuar(*a[:2])
        sys.exit(0)
    sys.exit(0 if main(*a[:3]) else 1)
